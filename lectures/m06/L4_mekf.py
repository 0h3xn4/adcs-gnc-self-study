"""m06.L4 - Multiplicative EKF for attitude (animated lecture).

Built on the approved M01 lectures and M06 L1-L2 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M06):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy/scipy from the same values the narration uses (asserted
  below): the norm of a unit quaternion after an additive correction, the condition number of the 4 x 4
  sample covariance of unit quaternions for 10 deg and 1 deg errors, the tilt of a one-axis error cloud
  after propagation, the angle between a measured and a predicted unit vector, one simulated MEKF run
  (attitude error inside its 3-sigma bounds, bias estimates settling on the truth) and the average NEES of
  fifteen simulated runs against its chi-square band;
- after every animation a layout check reports content outside the grid, text below the phone
  minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m06.py, lesson m06 L4): the lecture never shows or speaks the attitude block
of the measurement Jacobian, its formula or its elements (derivation D7, drill g_meas_jacobian): it shows
"b - b_hat ~ H_theta dtheta" and points to D7. It never shows the discrete process noise Q_d, its formula
or a number from it (derivation D6, drill g_1axis_prop), nor F, G or Phi written as matrices (the lesson
says "read off F and G"): only the lesson's error equations and P^- = Phi P^+ Phi^T + Q_d. The one-axis
cloud shows only the sign of P_theta_beta (a tilt, no numbers; drill g_bias_cross). No reset quaternion is
computed with numbers (drill g_reset_dq): the reset is shown as formulas and as a picture. The lecture does
not answer the "Check yourself" questions (why three states, the other side of the reset, causes of a high
NEES) beyond what the lesson's Read section states, and it does not run or describe the notebook's
one-sensor experiment. Inside this file, F and G come from central differences of the lesson's error
equations, Phi and Q_d from Van Loan's matrix exponential (M&C Eqs. 6.56-6.58, as a power series), the
measurement Jacobian from central differences, and the reset uses the rotation vector (first-order equal to
the lesson's [dtheta/2; 1], M&C p. 239): no analytic Jacobian, Q_d or quaternion product is written down.
The simulation uses scipy's Rotation (active, scalar-last): A_BN = R.as_matrix().T, so
q_true = dq(dtheta) (x) q_hat becomes R_true = R_hat * Rotation.from_rotvec(dtheta) (asserted).

Course conventions (lesson m06 L4, M&C): q_true = dq(dtheta) (x) q_hat, dq ~ [dtheta/2; 1], dtheta in body
axes; error state [dtheta; dbeta], dbeta = beta_true - beta_hat; omega_hat = omega_meas - beta_hat;
d(dtheta)/dt = -[omega_hat x] dtheta - dbeta - eta_v, d(dbeta)/dt = eta_u; b = A(q_true) r + v, R = sigma^2 I3;
update dx = K (b - b_hat); reset q+ = dq(dtheta+) (x) q-, beta+ = beta- + dbeta+, dx <- 0. M&C write the
error vector as dvartheta; the lecture writes dtheta as the lesson does. Every cited narration block is
listed in L4_mekf.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from scipy.stats import chi2

from gnclab.lecture_anim import (BG, GAP, QUESTION_PAUSE, SENTENCE_PAUSE, TONES, LectureScene, agenda,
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
TRUE_C = WHITE                    # truth
EST = YELLOW                      # the estimate (q_hat, beta_hat), highlights
ERR = "#58c4dd"                   # the error state, covariance, corrections
MEAS = GREEN                      # measurements, "right"
BAD = RED                         # wrong: the additive update, bias leaking into attitude
NC = GREY_B                       # axes, captions

MT = 48
MS = 44
TX = 32
TS = 30
SW = 7

PAUSE = 1.5                       # prediction pause (intended silence)
QPAUSE = 2.5                      # quick-check pause (intended silence)
D2R = np.pi / 180

# ----------------------------------------------------------------------------
# numbers (numpy/scipy only); narration and screen use exactly these
# ----------------------------------------------------------------------------
# chapter 1: an additive correction breaks the unit norm (4-D, scalar last)
Q_HAT = np.array([0.2, 0.3, 0.4, 0.0])
Q_HAT[3] = np.sqrt(1 - np.sum(Q_HAT[:3] ** 2))
KNU = np.array([0.06, -0.04, 0.05, 0.03])            # a correction K nu
NORM_ADD = np.linalg.norm(Q_HAT + KNU)
assert abs(np.linalg.norm(Q_HAT) - 1) < 1e-12 and f"{NORM_ADD:.2f}" == "1.05"

# chapter 1: unit quaternions near the truth (identity) for isotropic errors; 4 x 4 sample covariance
_rq = np.random.default_rng(7)


def cond_unit(sd_deg, n=200000):
    v = _rq.normal(size=(n, 3)) * sd_deg * D2R
    q = Rot.from_rotvec(v).as_quat()                  # unit, scalar last, q4 > 0 near the identity
    assert np.allclose(np.linalg.norm(q, axis=1), 1)
    ev = np.linalg.eigvalsh(np.cov(q.T))
    return ev[-1] / ev[0]


COND10, COND1 = cond_unit(10.0), cond_unit(1.0)
assert 80 < COND10 < 100 and 8000 < COND1 < 10000
C10_S, C1_S = f"{round(COND10, -1):.0f}", f"{round(COND1, -3):,.0f}".replace(",", r"\,")
assert C10_S == "90" and C1_S == r"9\,000"

# chapter 2: a one-axis error cloud (dtheta, dbeta) in display units, held for a while (no rate, no noise)
_rc = np.random.default_rng(11)
CLOUD = _rc.normal(size=(140, 2)) * [0.45, 0.45]
T_HOLD = 1.5                                          # display shear: dtheta -> dtheta - T dbeta
CLOUD_AFTER = CLOUD.copy()
CLOUD_AFTER[:, 0] -= T_HOLD * CLOUD[:, 1]
C_BEFORE, C_AFTER = np.cov(CLOUD.T), np.cov(CLOUD_AFTER.T)
assert abs(C_BEFORE[0, 1]) < 0.02 and C_AFTER[0, 1] < -0.2      # positive dbeta -> negative dtheta


# the attitude conventions of the simulation (asserted): A_BN = R^T, A(dth) = I - [dth x] to first order
def A_of(R):
    return R.as_matrix().T


def A_err(dth):
    return Rot.from_rotvec(dth).as_matrix().T


_Rt = Rot.from_rotvec([0.3, -0.5, 0.9])
_dth = np.array([0.01, -0.02, 0.015])
_sk = np.array([[0, -_dth[2], _dth[1]], [_dth[2], 0, -_dth[0]], [-_dth[1], _dth[0], 0]])
assert np.allclose(A_err(_dth), np.eye(3) - _sk, atol=1e-3)
_Rh = _Rt * Rot.from_rotvec(_dth).inv()                       # q_true = dq (x) q_hat
assert np.allclose(A_of(_Rt), A_err(_dth) @ A_of(_Rh))

# chapter 3: one vector measurement; the angle between b and b_hat
R_REF = np.array([0.0, 0.6, 0.8])
_Rh3 = Rot.from_rotvec([0.4, 0.2, -0.3])
_e3 = np.array([0.5, -0.6, 0.3]) * D2R                        # the true attitude error
_v3 = np.array([0.004, 0.002, -0.003])                         # sensor noise
B_HAT3 = A_of(_Rh3) @ R_REF
B_MEAS3 = A_err(_e3) @ A_of(_Rh3) @ R_REF + _v3
B_MEAS3 /= np.linalg.norm(B_MEAS3)
ANG3 = np.degrees(np.arccos(np.clip(B_HAT3 @ B_MEAS3, -1, 1)))
assert f"{ANG3:.1f}" == "1.0"


# chapter 5: the simulated MEKF (numerical F, G, H; Van Loan as a power series; rotation-vector reset)
def jac_cd(f, x, eps=1e-6):
    return np.array([(f(x + eps * e) - f(x - eps * e)) / (2 * eps) for e in np.eye(len(x))]).T


def _cross(a, b):
    return np.array([a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]])


def err_dyn(x, w):                    # lesson: d(dth)/dt = -[w x] dth - dbeta, d(dbeta)/dt = 0 (+ noise)
    return np.concatenate([-_cross(w, x[:3]) - x[3:], np.zeros(3)])


def noise_in(n):                      # eta_v enters d(dth) with a minus sign, eta_u enters d(dbeta)
    return np.concatenate([-n[:3], n[3:]])


G_NUM = jac_cd(noise_in, np.zeros(6))


def expm_series(X, n=10):
    out, term = np.eye(len(X)), np.eye(len(X))
    for k in range(1, n + 1):
        term = term @ X / k
        out = out + term
    return out


def prop_mats(w, dt, sv, su):
    F = jac_cd(lambda x: err_dyn(x, w), np.zeros(6))
    Qc = np.diag([sv ** 2] * 3 + [su ** 2] * 3)
    M = np.zeros((12, 12))
    M[:6, :6], M[:6, 6:], M[6:, 6:] = -F, G_NUM @ Qc @ G_NUM.T, F.T
    B = expm_series(M * dt)
    Phi = B[6:, 6:].T
    return Phi, Phi @ B[:6, 6:]


DT, NSTEP, SV, SU, SIG = 0.1, 2000, 1e-3, 3e-5, 0.01
R_REFS = np.array([[1.0, 0.0, 0.0], [0.0, 0.6, 0.8]])
BETA0 = np.array([0.3, -0.25, 0.1]) * D2R
P0 = np.diag([(5 * D2R) ** 2] * 3 + [(0.5 * D2R) ** 2] * 3)


def mekf_run(seed, e0=None):
    rng = np.random.default_rng(seed)
    Rt = Rot.random(random_state=rng)
    beta = BETA0.copy()
    P = P0.copy()
    if e0 is None:
        e0 = rng.multivariate_normal(np.zeros(6), P0)
    Rh = Rt * Rot.from_rotvec(e0[:3]).inv()            # q_true = dq(e0) (x) q_hat
    bh = beta - e0[3:]
    E, S, B, BT, NEES, DX = [], [], [], [], [], []
    for k in range(NSTEP):
        if k % 10 == 0:                                   # two vectors once per second, reset after each
            for r in R_REFS:
                m = A_of(Rt) @ r + SIG * rng.normal(size=3)
                m /= np.linalg.norm(m)
                Ah = A_of(Rh)
                Ht = jac_cd(lambda d: A_err(d) @ Ah @ r, np.zeros(3))
                H = np.hstack([Ht, np.zeros((3, 3))])
                K = P @ H.T @ np.linalg.inv(H @ P @ H.T + SIG ** 2 * np.eye(3))
                dx = K @ (m - Ah @ r)
                IKH = np.eye(6) - K @ H
                P = IKH @ P @ IKH.T + SIG ** 2 * K @ K.T           # Joseph form
                Rh = Rh * Rot.from_rotvec(dx[:3])                  # reset: q+ = dq(dth+) (x) q-
                bh = bh + dx[3:]
                if k == 10 and not DX:
                    DX.append(dx.copy())
        C = A_of(Rt) @ A_of(Rh).T                                  # A(dq) = A(q_true) A(q_hat)^T
        e = np.concatenate([Rot.from_matrix(C.T).as_rotvec(), beta - bh])
        E.append(e)
        S.append(np.sqrt(np.diag(P)))
        B.append(bh.copy())
        BT.append(beta.copy())
        NEES.append(e @ np.linalg.solve(P, e))
        w = np.array([0.05 * np.sin(0.02 * k), 0.03, -0.04 * np.cos(0.01 * k)])
        wm = w + beta + SV / np.sqrt(DT) * rng.normal(size=3)
        Rt = Rt * Rot.from_rotvec(w * DT)
        beta = beta + SU * np.sqrt(DT) * rng.normal(size=3)
        wh = wm - bh                                               # omega_hat = omega_meas - beta_hat
        Rh = Rh * Rot.from_rotvec(wh * DT)                         # exact constant-rate step
        Phi, Qd = prop_mats(wh, DT, SV, SU)
        P = Phi @ P @ Phi.T + Qd
    return dict(e=np.array(E), s=np.array(S), b=np.array(B), bt=np.array(BT), nees=np.array(NEES), dx=DX[0])


E0_DEG = np.array([5.0, -3.0, 4.0])                     # start attitude error (deg, rotation vector)
START_DEG = np.linalg.norm(E0_DEG)                      # a 7.07 deg rotation
assert 6.5 < START_DEG < 7.5                            # "start 7° off", "about seven degrees off"
RUN = mekf_run(3, e0=np.concatenate([E0_DEG * D2R, BETA0]))   # bias estimate starts at 0
TT = np.arange(NSTEP) * DT
E1, S1 = RUN["e"][:, 0] / D2R, RUN["s"][:, 0] / D2R
assert np.all(np.abs(RUN["e"]) < 3 * RUN["s"])                    # every error inside its 3-sigma bound
assert S1[0] > 2.0 * S1[-1]                               # the bounds shrink
BH, BTR = RUN["b"] / D2R, RUN["bt"] / D2R
_settle = np.maximum.accumulate(np.max(np.abs(BH - BTR), axis=1)[::-1])[::-1]   # worst error from k on
I_SET = int(np.argmax(_settle < 0.05))
T_SET = TT[I_SET]
assert 10 < T_SET < 20                                            # "in less than twenty seconds"
assert np.all(np.abs(RUN["e"][I_SET:, 3:]) < 3 * RUN["s"][I_SET:, 3:])
DX0 = RUN["dx"]

N_MC = 15
NEES_MC = np.array([mekf_run(100 + i)["nees"] for i in range(N_MC)]).mean(axis=0)
BAND = chi2.ppf([0.025, 0.975], 6 * N_MC) / N_MC
F_IN = np.mean((NEES_MC > BAND[0]) & (NEES_MC < BAND[1]))
assert 5.0 < NEES_MC.mean() < 7.0 and F_IN > 0.85 and NEES_MC.max() < 11.5
assert f"{BAND[0]:.1f}" == "4.4" and f"{BAND[1]:.1f}" == "7.9"


# ----------------------------------------------------------------------------
# drawing helpers (as in M06 L1 / L2)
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


def chip(text, color, w=2.2, h=0.95, fs=TX):
    lab = Text(text, font_size=fs, color=color)
    w = max(w, lab.width + 0.5)  # never let the label overflow the box
    box = RoundedRectangle(width=w, height=h, corner_radius=0.12, stroke_color=color, stroke_width=5,
                           fill_color="#13253d", fill_opacity=1)
    box.audit_ok = True
    return VGroup(box, lab.move_to(box))


def mchip(tex, color, w=2.2, h=0.95, fs=MS):
    lab = MathTex(tex, font_size=fs, color=color)
    w = max(w, lab.width + 0.5)  # never let the label overflow the box
    box = RoundedRectangle(width=w, height=h, corner_radius=0.12, stroke_color=color, stroke_width=5,
                           fill_color="#13253d", fill_opacity=1)
    box.audit_ok = True
    return VGroup(box, lab.move_to(box))


def cov_ellipse(C, center, k=2.0, color=ERR, sw=6):
    w, V = np.linalg.eigh(C)
    ang = np.arctan2(V[1, 1], V[0, 1])
    e = Ellipse(width=2 * k * np.sqrt(w[1]), height=2 * k * np.sqrt(w[0]), color=color, stroke_width=sw)
    e.rotate(ang).move_to(center)
    e.audit_ok = True
    return e


def dots_at(pts, color, r=0.05, opacity=0.85):
    g = VGroup(*[Dot([p[0], p[1], 0], radius=r, color=color, fill_opacity=opacity) for p in pts])
    for d_ in g:
        d_.audit_ok = True
    return g


def sat_icon(c, s=1.0):
    """A generic satellite sketch: box body, two panels, a sensor cone."""
    c = np.asarray(c, float)
    body = Square(side_length=1.1 * s, color=WHITE, stroke_width=5, fill_color="#2a3b55", fill_opacity=1).move_to(c)
    pl = Rectangle(width=1.9 * s, height=0.7 * s, color=ERR, stroke_width=5, fill_color="#1d4058",
                   fill_opacity=1).next_to(body, LEFT, buff=0.35 * s)
    pr = pl.copy().next_to(body, RIGHT, buff=0.35 * s)
    bl = Line(body.get_left(), pl.get_right(), color=WHITE, stroke_width=5)
    br = Line(body.get_right(), pr.get_left(), color=WHITE, stroke_width=5)
    cone = Polygon(c + s * np.array([-0.18, 0.55, 0]), c + s * np.array([0.18, 0.55, 0]),
                   c + s * np.array([0.45, 1.15, 0]), c + s * np.array([-0.45, 1.15, 0]),
                   color=EST, stroke_width=5)
    g = VGroup(pl, pr, bl, br, body, cone)
    for m in g:
        m.audit_ok = True
    return g


class Lecture(LectureScene):
    lecture_id = "m06.L4"
    title = "Multiplicative EKF for attitude"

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

    def construct(self):
        self.intro()
        self.ch_split()
        self.ch_prop()
        self.ch_update()
        self.ch_reset()
        self.ch_check()
        self.ch_recap()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def circle_sketch(self, c, R, cap=True):
        """The unit quaternions drawn as a circle (a sketch of the unit sphere in four dimensions)."""
        circ = ok(Circle(radius=R, color=NC, stroke_width=5).move_to(c))
        lab = Text("unit quaternions (sketch)", font_size=TS, color=NC)
        lab.move_to([c[0], c[1] - R - 0.45, 0])
        return circ, (lab if cap else VGroup())

    def pt(self, c, R, deg, rad=1.0):
        return np.asarray(c, float) + rad * R * dirv(deg)

    def plot_axes(self, x0, x1, y0, y1, yzero, xlab=None, ylab=None):
        ax = VGroup(ok(arrow2([x0, yzero, 0], [x1 + 0.25, yzero, 0], NC, 5, 0.2)),
                    ok(arrow2([x0, y0, 0], [x0, y1 + 0.2, 0], NC, 5, 0.2)))
        labs = VGroup()
        if xlab is not None:
            labs.add(xlab.next_to([x1 + 0.25, yzero, 0], RIGHT, buff=0.12))
        if ylab is not None:
            labs.add(ylab.next_to([x0 + 0.15, y1 + 0.1, 0], RIGHT, buff=0.1))
        return ax, labs

    def sim_plots(self, compact=False):
        """Top: attitude error 1 (deg) with +-3 sigma. Bottom: the three bias estimates and the truth (deg/s)."""
        x0, x1 = CX0 + 0.6, CX1 - 1.6
        kx = (x1 - x0) / TT[-1]
        # top panel
        y_t, ky_t = 1.35, 0.45                 # centre and scale (units per degree)
        assert ky_t * 3 * S1.max() < 0.95 and ky_t * np.abs(E1).max() < 0.95
        ax_t, lab_t = self.plot_axes(x0, x1, y_t - 1.2, y_t + 1.0, y_t,
                                     MathTex(r"t", font_size=MS, color=NC),
                                     MathTex(r"\delta\theta_1\ (\mathrm{deg})", font_size=MS, color=TRUE_C))
        st = 4
        env = VGroup(*[polyline([[x0 + kx * t_, y_t + s * ky_t * 3 * v, 0] for t_, v in zip(TT[::st], S1[::st])],
                                ERR, 6) for s in (1, -1)])
        err = polyline([[x0 + kx * t_, y_t + ky_t * v, 0] for t_, v in zip(TT[::st], E1[::st])], TRUE_C, 4)
        lab_s = MathTex(r"\pm 3\sigma", font_size=MS, color=ERR).move_to([x1 + 0.75, y_t + ky_t * 3 * S1[-1] + 0.3, 0])
        # bottom panel
        y_b, ky_b = -1.65, 2.2                 # units per deg/s
        assert ky_b * np.abs(BTR).max() < 1.15 and ky_b * np.abs(BH).max() < 1.2
        ax_b, lab_b = self.plot_axes(x0, x1, y_b - 1.25, y_b + 1.2, y_b,
                                     MathTex(r"200\ \mathrm{s}", font_size=MS, color=NC),
                                     MathTex(r"\hat\beta\ (\mathrm{deg/s})", font_size=MS, color=EST))
        truth = VGroup(*[DashedVMobject(polyline([[x0 + kx * t_, y_b + ky_b * v, 0]
                                                  for t_, v in zip(TT[::st], BTR[::st, i])], TRUE_C, 4),
                                        num_dashes=60) for i in range(3)])
        for d in truth:
            d.audit_ok = True
            for sm in d.submobjects:
                sm.audit_ok = True
        est = VGroup(*[polyline([[x0 + kx * t_, y_b + ky_b * v, 0] for t_, v in zip(TT[::st], BH[::st, i])],
                                EST, 6) for i in range(3)])
        tl = MathTex(r"\text{truth}", font_size=MS, color=TRUE_C).move_to([x1 + 0.6, y_b + ky_b * BTR[-1, 0] + 0.05, 0])
        return dict(ax_t=ax_t, lab_t=lab_t, env=env, err=err, lab_s=lab_s, ax_b=ax_b, lab_b=lab_b, truth=truth,
                    est=est, tl=tl, x0=x0, kx=kx)

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 6 · about 9 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(card, CX1 - CX0 - 0.6)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.mark_small(card[0])

        sat = sat_icon([0, 0.6, 0], 1.0)
        cap = Text("generic sketch", font_size=TS, color=NC).move_to([3.9, 1.6, 0])
        loop = VGroup(chip("gyro", EST, 2.3, 0.85), chip("vectors", MEAS, 2.3, 0.85),
                      chip("one filter", ERR, 2.6, 0.85)).arrange(RIGHT, buff=0.9).move_to([0, -1.75, 0])
        arr = VGroup(ok(arrow2(loop[0].get_right() + 0.08 * RIGHT, loop[1].get_left() - 0.08 * RIGHT, NC, 5, 0.2)),
                     ok(arrow2(loop[1].get_right() + 0.08 * RIGHT, loop[2].get_left() - 0.08 * RIGHT, NC, 5, 0.2)))
        txt = ("Welcome to Module six, lesson four. Today the gyro, the vector sensors and the snapshot solution come "
               "together in one filter. It is called the multiplicative EKF, or MEKF.")
        with self.S(txt, cite="M&C §6.1.3, p. 239") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, max(0.0, T[1][0] - 0.2))
            self.play(FadeOut(card), FadeIn(sat), FadeIn(cap), run_time=1.0)
            self.play(LaggedStart(FadeIn(loop[0]), GrowArrow(arr[0]), FadeIn(loop[1]), GrowArrow(arr[1]),
                                  FadeIn(loop[2]), lag_ratio=0.4), run_time=2.4)

        line = VGroup(chip("1969 · SPARS", WHITE, 3.0, 0.85), chip("NASA MMS", WHITE, 2.6, 0.85),
                      chip("many missions", WHITE, 3.2, 0.85)).arrange(RIGHT, buff=0.6).move_to([0, -1.75, 0])
        self.fitw(line, CX1 - CX0 - 0.3)
        arl = VGroup(ok(arrow2(line[0].get_right() + 0.06 * RIGHT, line[1].get_left() - 0.06 * RIGHT, NC, 5, 0.18)),
                     ok(arrow2(line[1].get_right() + 0.06 * RIGHT, line[2].get_left() - 0.06 * RIGHT, NC, 5, 0.18)))
        surv = Text("2005 survey: “the method of choice”", font_size=TX, color=EST).move_to([0, -2.75, 0])
        self.fitw(surv, CX1 - CX0 - 0.4)
        txt = ("The idea was first applied more than half a century ago, in an attitude reference system called Spars. "
               "It was later developed for NASA's Multimission Modular Spacecraft, and applied to a great number of "
               "space missions. A later survey calls it the method of choice for the great majority of applications.")
        with self.S(txt, cite="M&C §6.1.3, p. 239; Markley et al. 2005, §II.C, p. 7; §XII, p. 27") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(line[0])], keep=[sat, cap], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(arl[0]), FadeIn(line[1]), run_time=1.0)
            self.play(GrowArrow(arl[1]), FadeIn(line[2]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(surv), run_time=1.0)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is lesson four. Lesson one gave you the EKF, lesson two the sensor models, and lesson three a "
               "snapshot of the attitude. Today all three meet. Lesson five then brings the unscented filter.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[3], color=YELLOW, scale_factor=1.08), run_time=1.2)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[Indicate(lessons[i], color=GREY_B, scale_factor=1.06) for i in range(3)],
                                  lag_ratio=0.5), run_time=2.4)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[4], color=GREY_B, scale_factor=1.06), run_time=1.2)

        # recap of M06 L3 -------------------------------------------------------
        h_back = band_title("From lesson 3")
        th = self.l3_thumbs()
        txt = ("First, a short look back. Two directions that are not parallel fix the attitude. Davenport's method "
               "takes the eigenvector for the largest eigenvalue. And a direction tells you nothing about a turn "
               "around itself.")
        with self.S(txt, cite="M&C §5.1, p. 184; §5.3.1, p. 188, Eq. (5.23); §5.5.2, pp. 206–207, Eq. (5.114)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Text("1 · explain why attitude needs a", font_size=TX),
            Text("     multiplicative error and a reset", font_size=TX),
            Text("2 · propagate and update the", font_size=TX),
            Text("     six-state MEKF", font_size=TX),
            Text("3 · show that it is consistent", font_size=TX),
            Text("     and finds the gyro bias", font_size=TX),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, explain why attitude needs a multiplicative error and a "
               "reset. Second, propagate and update the six state filter. Third, show that it is consistent, and "
               "that it finds the gyro bias.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k, grp in enumerate((goals[0:2], goals[2:4], goals[4:6])):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(grp, shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["Four numbers, three freedoms", "Propagate with the gyro", "Update with a vector",
                        "The reset", "Is it working?", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five short ideas, then a recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l3_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.15)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.45, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.45, 0])

        def two(a, b):
            return VGroup(Text(a, font_size=TS), Text(b, font_size=TS)).arrange(DOWN, buff=0.12)
        # 1: two non-parallel directions
        c = mid(0) + np.array([-0.6, -0.9, 0])
        g = VGroup(ok(arrow2(c, c + 2.2 * dirv(15), MEAS, 6, 0.24)), ok(arrow2(c, c + 2.0 * dirv(80), MEAS, 6, 0.24)),
                   MathTex(r"\mathbf b_1", font_size=MS, color=MEAS).move_to(c + 2.0 * dirv(15) + 0.45 * DOWN),
                   MathTex(r"\mathbf b_2", font_size=MS, color=MEAS).move_to(c + 2.0 * dirv(80) + 0.5 * LEFT))
        out.append(VGroup(g, cap(0, two("two directions", "fix the attitude"))))
        # 2: four eigenvalues, the largest one chosen
        c = mid(1) + np.array([-1.35, -1.1, 0])
        hs = [2.1, 0.9, -0.6, -0.4]
        g = VGroup(*[ok(Rectangle(width=0.5, height=abs(h), stroke_width=4, color=EST if i == 0 else NC,
                                  fill_color=EST if i == 0 else NC, fill_opacity=0.8)
                        .move_to(c + np.array([0.75 * i, 0.6 + h / 2, 0]))) for i, h in enumerate(hs)],
                   ok(Line(c + np.array([-0.4, 0.6, 0]), c + np.array([2.7, 0.6, 0]), color=NC, stroke_width=4)))
        out.append(VGroup(g, cap(1, two("top eigenvector", "of K"))))
        # 3: no information about a turn around the direction itself
        c = mid(2) + np.array([0.0, -1.0, 0])
        g = VGroup(ok(arrow2(c, c + 2.1 * UP, MEAS, 6, 0.24)),
                   ok(Ellipse(width=1.6, height=0.45, color=BAD, stroke_width=5).move_to(c + 1.35 * UP)),
                   ok(arrow2(c + np.array([0.8, 1.3, 0]), c + np.array([0.6, 1.2, 0]), BAD, 5, 0.18)),
                   Text("?", font_size=40, color=BAD).move_to(c + np.array([1.2, 1.75, 0])))
        out.append(VGroup(g, cap(2, two("no information", "about its own axis"))))
        return out

    # ==================================================================
    # 1 · Four numbers, three freedoms
    # ==================================================================
    def ch_split(self):
        hd = self.heading("1 · Four numbers, three freedoms")
        c, R = np.array([LX, 0.15, 0]), 2.15
        circ, clab = self.circle_sketch(c, R)
        a_hat = 40
        qh = Dot(self.pt(c, R, a_hat), radius=0.11, color=EST)
        qh_l = MathTex(r"\hat q", font_size=MT, color=EST).move_to(self.pt(c, R, a_hat, 1.0) + np.array([0.45, -0.15, 0]))
        x7 = MathTex(r"\mathbf x = \begin{bmatrix} q \\ \boldsymbol\beta \end{bmatrix}", r"\in \mathbb R^7",
                     font_size=MT).move_to([RX, 1.6, 0])
        txt = ("Start with the obvious idea. Put the quaternion and the gyro bias into one state, seven numbers. Then "
               "run the EKF of lesson one on it.")
        with self.S(txt, cite="M&C §6.1.2, p. 237") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), Create(circ), FadeIn(clab), FadeIn(qh), FadeIn(qh_l)], rt=1.2)
            self.at(t, T[1][0])
            self.play(Write(x7), run_time=1.5)

        upd = MathTex(r"\hat q^+ = \hat q^- + K\nu", font_size=MT, color=WHITE).move_to([RX, 0.1, 0])
        qn = Text("still a unit quaternion?", font_size=TX, color=EST).move_to([RX, -0.9, 0])
        txt = "Before I show it. The update adds a correction to a unit quaternion. Is the sum still a unit quaternion?"
        with self.S(txt, tone="question") as t:
            self.swap([Write(upd), FadeIn(qn)], keep=[hd, circ, clab, qh, qh_l, x7], rt=1.2)
        self.wait(PAUSE)

        p_add = self.pt(c, R, a_hat + 14, 1.2)
        add = ok(arrow2(qh.get_center(), p_add, BAD, 6, 0.22))
        dot_add = Dot(p_add, radius=0.1, color=BAD)
        nrm = MathTex(r"\|\hat q^- + K\nu\| = " + f"{NORM_ADD:.2f}", font_size=MT, color=BAD).move_to([RX, -0.9, 0])
        self.fitw(nrm, RW - 0.2)
        brk = VGroup(Text("an additive update", font_size=TX, color=BAD),
                     Text("breaks the norm", font_size=TX, color=BAD)).arrange(DOWN, buff=0.12).move_to([RX, -2.0, 0])
        self.fitw(brk, RW - 0.2)
        txt = ("Let's compute one. The sum has a norm of one point zero five. In general, an additive update breaks "
               "the unit norm.")
        with self.S(txt, cite="M&C §6.1.2, p. 237, Eq. (6.1)") as t:
            T = self.sent_times(t, txt)
            self.swap([GrowArrow(add), FadeIn(dot_add)], keep=[hd, circ, clab, qh, qh_l, x7, upd], rt=1.2)
            self.play(FadeIn(nrm), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(brk), run_time=1.0)

        # the deeper trap: the cloud of unit-norm estimates is flat in one direction
        cz = np.array([LX, -5.4, 0])
        Rz = 6.6
        angs = (_rc.normal(size=90) * 7.0 + 90)
        angs = angs[np.abs(angs - 90) < 19]
        pts = np.array([cz[:2] + Rz * np.array([np.cos(a * D2R), np.sin(a * D2R)]) for a in angs])
        arc = ok(Arc(radius=Rz, start_angle=(90 - 24) * D2R, angle=48 * D2R, arc_center=cz, color=NC, stroke_width=5))
        cl = dots_at(pts, EST, 0.06)
        ell = cov_ellipse(np.cov(pts.T), pts.mean(axis=0).tolist() + [0], 2.0, ERR, 6)
        assert ell.height < 0.25 * ell.width
        zlab = Text("unit-norm estimates (sketch)", font_size=TS, color=NC).move_to([LX, -1.85, 0])
        self.fitw(zlab, LW - 0.2)
        cond = VGroup(MathTex(r"\text{error } 10^\circ:\ \ \lambda_{\max}/\lambda_{\min} \approx " + C10_S,
                              font_size=MS, color=WHITE),
                      MathTex(r"\text{error } 1^\circ:\ \ \lambda_{\max}/\lambda_{\min} \approx " + C1_S,
                              font_size=MS, color=BAD)).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.fitw(cond, RW - 0.2)
        cond.move_to([RX, 0.9, 0])
        illc = VGroup(Text("4 × 4 covariance:", font_size=TX, color=ERR),
                      Text("ill-conditioned, not singular", font_size=TX, color=ERR)).arrange(DOWN, buff=0.15)
        self.fitw(illc, RW - 0.2)
        illc.move_to([RX, -1.2, 0])
        txt = ("There is a deeper trap. Say you keep the norm at one anyway. Then the cloud of estimates hugs the "
               "sphere, and its covariance matrix is flat in one direction. The smaller the errors, the flatter "
               "it gets. The book calls this ill conditioned, though not singular.")
        with self.S(txt, cite="M&C §6.1.2, p. 238, Eq. (6.8) and footnote 2") as t:
            T = self.sent_times(t, txt)
            self.swap([Create(arc), FadeIn(zlab)], keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(cl), run_time=1.2)
            self.play(Create(ell), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(cond[0]), run_time=0.9)
            self.play(FadeIn(cond[1]), run_time=0.9)
            self.at(t, T[3][0])
            self.play(FadeIn(illc), run_time=1.0)

        # the fix: a global estimate and a small local error
        a_true = a_hat + 22
        qt = Dot(self.pt(c, R, a_true), radius=0.11, color=TRUE_C)
        qt_l = MathTex(r"q_{\mathrm{true}}", font_size=MT, color=TRUE_C).move_to(self.pt(c, R, a_true, 1.0) +
                                                                                np.array([0.55, 0.3, 0]))
        err_arc = ok(Arc(radius=R, start_angle=a_hat * D2R, angle=(a_true - a_hat) * D2R, arc_center=c, color=ERR,
                         stroke_width=9))
        dlab = MathTex(r"\delta\boldsymbol\theta", font_size=MT, color=ERR).move_to(
            self.pt(c, R, (a_hat + a_true) / 2, 0.8))
        split = MathTex(r"q_{\mathrm{true}} = ", r"\delta q(\delta\boldsymbol\theta)", r"\otimes", r"\hat q",
                        font_size=MT).move_to([RX, 1.6, 0])
        split[1].set_color(ERR)
        split[3].set_color(EST)
        txt = ("The MEKF splits the attitude in two. The estimate is a full unit quaternion. On top of it sits a "
               "small error rotation, delta q of delta theta, multiplied on the left.")
        with self.S(txt, cite="M&C §6.1.3, p. 239, Eq. (6.11)") as t:
            T = self.sent_times(t, txt)
            self.swap([Create(circ), FadeIn(clab), FadeIn(qh), FadeIn(qh_l)], keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(Indicate(qh, color=EST, scale_factor=1.6), Write(split[3]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(qt), FadeIn(qt_l), Create(err_arc), FadeIn(dlab), run_time=1.4)
            self.play(Write(VGroup(split[0], split[1], split[2])), run_time=1.4)

        dq = MathTex(r"\delta q \approx \begin{bmatrix} \delta\boldsymbol\theta/2 \\ 1 \end{bmatrix}",
                     font_size=MT, color=ERR).move_to([RX, 0.05, 0])
        three = VGroup(Text("3 numbers, no constraint", font_size=TX, color=ERR),
                       Text("in body axes", font_size=TX, color=ERR)).arrange(DOWN, buff=0.15).move_to([RX, -1.6, 0])
        self.fitw(three, RW - 0.2)
        txt = ("To first order, delta q is delta theta over two, with a one at the end. Delta theta has three numbers "
               "and no constraint. And because delta q sits on the left, delta theta lives in body axes.")
        with self.S(txt, cite="M&C §6.2.1.1, p. 241, Eq. (6.16); §6.1.3, p. 239") as t:
            T = self.sent_times(t, txt)
            self.swap([Write(dq)], keep=[hd, circ, clab, qh, qh_l, qt, qt_l, err_arc, dlab, split], rt=1.4)
            self.at(t, T[1][0])
            self.play(FadeIn(three[0]), Indicate(dlab, color=ERR, scale_factor=1.3), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(three[1]), Indicate(split[1], color=ERR, scale_factor=1.1), run_time=1.2)

        # the error state and its 6 x 6 covariance
        dx = MathTex(r"\Delta\mathbf x = \begin{bmatrix} \delta\boldsymbol\theta \\ \Delta\boldsymbol\beta \end{bmatrix}",
                     r"\in \mathbb R^6", font_size=MT).move_to([LX, 1.0, 0])
        dx[0].set_color(ERR)
        dbeta = MathTex(r"\Delta\boldsymbol\beta = \boldsymbol\beta_{\mathrm{true}} - \hat{\boldsymbol\beta}",
                        font_size=MS, color=EST).move_to([LX, -0.9, 0])
        self.fitw(dbeta, LW - 0.2)
        cell = 0.5
        g0 = np.array([RX - 1.5, 1.6, 0])
        grid = VGroup()
        for i in range(6):
            for j in range(6):
                col = ERR if (i < 3 and j < 3) else (EST if (i >= 3 and j >= 3) else MEAS)
                grid.add(ok(Square(side_length=cell, stroke_width=4, color=NC, fill_color=col, fill_opacity=0.55)
                            .move_to(g0 + np.array([(j + 0.5) * cell, -(i + 0.5) * cell, 0]))))
        plab = MathTex(r"P:\ 6\times 6", font_size=MT, color=WHITE).next_to(grid, DOWN, buff=0.35)
        txt = ("So the filter never estimates the quaternion itself. It estimates the small error, three angles, plus "
               "the bias error, three more. Six states, and a six by six covariance.")
        with self.S(txt, cite="M&C §6.1.3, p. 239, Eq. (6.12); §6.2.4, p. 257", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.swap([Write(dx[0])], keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(Indicate(dx[0], color=ERR, scale_factor=1.08), FadeIn(dbeta), run_time=1.4)
            self.at(t, T[2][0])
            self.play(FadeIn(dx[1]), FadeIn(grid), FadeIn(plab), run_time=1.4)

        # quick check: which are unit quaternions?
        a_id = 100
        qi = Dot(self.pt(c, R, a_id + (a_true - a_hat)), radius=0.11, color=ERR)
        qi_l = MathTex(r"\delta q", font_size=MT, color=ERR).move_to(self.pt(c, R, a_id + (a_true - a_hat), 1.0) +
                                                                    np.array([-0.4, 0.35, 0]))
        idm = ok(Dot(self.pt(c, R, a_id), radius=0.08, color=NC))
        idl = MathTex(r"I_q", font_size=MS, color=NC).move_to(self.pt(c, R, a_id, 1.0) + np.array([0.1, -0.5, 0]))
        qq = VGroup(Text("on the sphere?", font_size=TX, color=EST),
                    MathTex(r"q_{\mathrm{true}},\ \ \hat q,\ \ \delta q", font_size=MT, color=WHITE)
                    ).arrange(DOWN, buff=0.35).move_to([RX, 0.6, 0])
        txt = "Time for a quick check. Which of these are unit quaternions? The truth, the estimate, or the error?"
        with self.S(txt, tone="question") as t:
            self.swap([Create(circ), FadeIn(clab), FadeIn(qh), FadeIn(qh_l), FadeIn(qt), FadeIn(qt_l), FadeIn(qi),
                       FadeIn(qi_l), FadeIn(idm), FadeIn(idl), FadeIn(qq)], keep=[hd], rt=1.2)
        self.wait(QPAUSE)

        ans = Text("all three", font_size=40, color=MEAS).move_to([RX, -0.9, 0])
        rule = Text("the filter works on δθ", font_size=TX, color=ERR).move_to([RX, -1.9, 0])
        txt = ("All three are unit quaternions, and the error sits near the identity. The filter itself works on the "
               "three numbers of delta theta.")
        with self.S(txt, cite="M&C §6.1.3, p. 239", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(qt, color=MEAS, scale_factor=1.8), Indicate(qh, color=MEAS, scale_factor=1.8),
                      Indicate(qi, color=MEAS, scale_factor=1.8), FadeIn(ans), run_time=1.6)
            self.at(t, T[1][0])
            self.play(FadeIn(rule), run_time=1.0)

    # ==================================================================
    # 2 · Propagate with the gyro
    # ==================================================================
    def ch_prop(self):
        hd = self.heading("2 · Propagate with the gyro")
        flow = VGroup(mchip(r"\tilde{\boldsymbol\omega}", WHITE, 1.3, 1.0), MathTex("-", font_size=60),
                      mchip(r"\hat{\boldsymbol\beta}", EST, 1.3, 1.0), MathTex("=", font_size=60),
                      mchip(r"\hat{\boldsymbol\omega}", EST, 1.3, 1.0)).arrange(RIGHT, buff=0.2)
        self.fitw(flow, LW - 0.2)
        flow.move_to([LX, 1.7, 0])
        gl = Text("gyro", font_size=TS, color=NC).next_to(flow[0], DOWN, buff=0.15)
        txt = ("Between measurements, the gyro drives the estimate. Subtract the estimated bias from the gyro rate. "
               "That gives omega hat.")
        with self.S(txt, cite="M&C §6.2.4, p. 257, Table 6.3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(flow[0]), FadeIn(gl)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(flow[1:3]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(flow[3:5]), run_time=1.0)

        # the estimate turns with omega hat; the bias estimate stays
        oc = np.array([LX, -1.25, 0])
        ang = ValueTracker(20.0)
        body = always_redraw(lambda: ok(arrow2(oc, oc + 1.45 * dirv(ang.get_value()), EST, 8, 0.28)))
        body2 = always_redraw(lambda: ok(arrow2(oc, oc + 1.0 * dirv(ang.get_value() + 90), EST, 6, 0.22)))
        ring = ok(Circle(radius=1.75, color=NC, stroke_width=4).move_to(oc))
        ql = MathTex(r"\hat q", font_size=MT, color=EST).move_to(oc + np.array([-2.25, 1.0, 0]))
        step = VGroup(Text("exact constant-rate step", font_size=TX, color=EST),
                      Text("(Module 1)", font_size=TX, color=NC)).arrange(DOWN, buff=0.15).move_to([RX, 1.7, 0])
        self.fitw(step, RW - 0.2)
        bconst = MathTex(r"\hat{\boldsymbol\beta}:\ \text{constant}", font_size=MT, color=EST).move_to([RX, 0.35, 0])
        txt = ("Then turn the estimated quaternion with omega hat, using the exact constant rate step from Module one. "
               "The bias estimate stays constant.")
        with self.S(txt, cite="M&C §6.2.2, p. 251, Eqs. (6.60)–(6.61); §4.7.1, pp. 143–144, Eqs. (4.31b), (4.32b)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ring), FadeIn(body), FadeIn(body2), FadeIn(ql), FadeIn(step)],
                      keep=[hd, flow, gl], rt=1.0)
            self.play(ang.animate.set_value(80), run_time=2.4, rate_func=linear)
            self.at(t, T[1][0])
            self.play(FadeIn(bconst), ang.animate.set_value(115), run_time=1.6, rate_func=linear)

        repl = VGroup(Text("gyro data replace", font_size=TX, color=WHITE),
                      Text("a dynamics model", font_size=TX, color=WHITE)).arrange(DOWN, buff=0.15)
        self.fitw(repl, RW - 0.2)
        repl.move_to([RX, -1.25, 0])
        txt = ("Many attitude filters use the gyro this way, in place of a dynamics model. Gyro data may well be more "
               "accurate than the models of the dynamics and torques, and this needs much less computation.")
        with self.S(txt, cite="M&C §6.2.1.4, pp. 245–246") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(repl), ang.animate.set_value(150), run_time=1.6, rate_func=linear)
            self.at(t, T[1][0])
            self.play(ang.animate.set_value(200), run_time=2.0, rate_func=linear)

        # the error state stays zero; only its covariance is propagated
        bx0 = LX - 2.3
        bars = VGroup(*[ok(Line([bx0 + 0.75 * i, -0.2, 0], [bx0 + 0.75 * i + 0.5, -0.2, 0],
                                color=ERR if i < 3 else EST, stroke_width=8)) for i in range(6)])
        bl = MathTex(r"\Delta\hat{\mathbf x} = 0", font_size=MT, color=ERR).move_to([LX, 1.2, 0])
        Pc = np.array([RX, 0.0, 0])
        pk = ValueTracker(1.0)
        pell = always_redraw(lambda: cov_ellipse(np.diag([0.25, 0.12]) * pk.get_value() ** 2, Pc, 2.0, ERR, 6))
        pl = MathTex(r"P", font_size=MT, color=ERR).move_to([RX, 2.0, 0])
        grows = Text("grows between updates", font_size=TX, color=ERR).move_to([RX, -2.3, 0])
        self.fitw(grows, RW - 0.2)
        txt = ("And the error state? It starts at zero after every reset, and it stays zero. There is nothing to "
               "propagate except its covariance, which grows.")
        with self.S(txt, cite="M&C §6.2.1, p. 240; §6.2.1.3, p. 245, Eq. (6.36); §12.3.7.1, p. 466, Eq. (12.131)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(bars), FadeIn(bl)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Indicate(bars, color=ERR, scale_factor=1.05), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(pell), FadeIn(pl), run_time=0.8)
            self.play(pk.animate.set_value(1.9), FadeIn(grows), run_time=2.0)

        eq1 = MathTex(r"\delta\dot{\boldsymbol\theta}", r"=", r"-[\hat{\boldsymbol\omega}\times]\,\delta\boldsymbol\theta",
                      r"-\Delta\boldsymbol\beta", r"-\boldsymbol\eta_v", font_size=MT)
        eq2 = MathTex(r"\Delta\dot{\boldsymbol\beta}", r"=", r"\boldsymbol\eta_u", font_size=MT)
        eqs = VGroup(eq1, eq2).arrange(DOWN, buff=1.2, aligned_edge=LEFT)
        self.fitw(eqs, CX1 - CX0 - 0.6)
        eqs.move_to([0, 1.5, 0])
        eq1[2].set_color(EST)
        eq1[3].set_color(BAD)
        eq1[4].set_color(NC)
        tags = VGroup(Text("turns", font_size=TX, color=EST), Text("bias leaks in", font_size=TX, color=BAD),
                      Text("gyro noise", font_size=TX, color=NC))
        for tg, part in zip(tags, eq1[2:5]):
            tg.next_to(part, DOWN, buff=0.35)
        tags[1].shift(0.5 * DOWN)
        txt = ("To first order, the error obeys these two equations. The first term turns delta theta with omega hat. "
               "The second lets a bias error leak straight into the attitude error. The third is the gyro noise.")
        with self.S(txt, cite="M&C §6.2.1.3, p. 245, Eq. (6.35); §6.2.4, p. 258, Eq. (6.82)") as t:
            T = self.sent_times(t, txt)
            self.swap([Write(eqs)], keep=[hd], rt=1.6)
            self.at(t, T[1][0])
            self.play(FadeIn(tags[0]), Indicate(eq1[2], color=EST, scale_factor=1.1), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(tags[1]), Indicate(eq1[3], color=BAD, scale_factor=1.15), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(tags[2]), Indicate(eq1[4], color=NC, scale_factor=1.15), run_time=1.0)

        pp = MathTex(r"P^- = \Phi P^+ \Phi^T + Q_d", font_size=MT, color=ERR).move_to([0, -1.25, 0])
        d6 = mchip(r"Q_d\text{: derivation D6}", EST, 5.2, 0.95).move_to([0, -2.45, 0])
        txt = ("Read off F and G from them. Then propagate P through the transition matrix Phi, and add Q d. The exact "
               "Q d for one axis is your derivation D six.")
        with self.S(txt, cite="M&C §12.3.7.1, p. 466, Eq. (12.131); §6.2.4, p. 258, Eq. (6.84)") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.swap([Write(pp)], keep=[hd, eqs, tags], rt=1.4)
            self.at(t, T[2][0])
            self.play(FadeIn(d6), run_time=1.0)

        # prediction: a positive bias error, held for a while
        O = np.array([LX + 0.2, -0.15, 0])
        ax = VGroup(ok(arrow2(O + 2.6 * LEFT, O + 2.6 * RIGHT, NC, 5, 0.2)),
                    ok(arrow2(O + 2.35 * DOWN, O + 2.45 * UP, NC, 5, 0.2)))
        xl = MathTex(r"\delta\theta", font_size=MS, color=ERR).move_to(O + np.array([2.55, -0.45, 0]))
        yl = MathTex(r"\Delta\beta", font_size=MS, color=EST).move_to(O + np.array([0.6, 2.45, 0]))
        s_ = ValueTracker(0.0)

        def cloud_pts():
            s = s_.get_value()
            p = CLOUD.copy()
            p[:, 0] -= s * T_HOLD * CLOUD[:, 1]
            return p
        dots = always_redraw(lambda: dots_at(cloud_pts() + O[:2], WHITE, 0.05, 0.8))
        ell = always_redraw(lambda: cov_ellipse(np.cov(cloud_pts().T), O, 2.0, ERR, 6))
        assert np.abs(CLOUD_AFTER).max() < 2.3 and np.abs(CLOUD).max() < 2.2
        oneax = Text("one axis, no rate, no noise", font_size=TS, color=NC).move_to([RX, 2.1, 0])
        self.fitw(oneax, RW - 0.2)
        qtxt = MathTex(r"\Delta\beta > 0 \ \Rightarrow\ \delta\theta\ ?", font_size=MT, color=EST).move_to([RX, 0.8, 0])
        txt = "Before I show it. A positive bias error, held for a while. Which way does the attitude error drift?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(ax), FadeIn(xl), FadeIn(yl), FadeIn(dots), FadeIn(ell), FadeIn(oneax), FadeIn(qtxt)],
                      keep=[hd], rt=1.2)
        self.wait(PAUSE)

        neg = MathTex(r"P_{\theta\beta} < 0", font_size=MT, color=BAD).move_to([RX, -0.6, 0])
        txt = ("Watch a cloud of possible errors. Each point with a positive bias error slides toward negative "
               "attitude error. The cloud tilts. So after propagation, P theta beta is negative.")
        with self.S(txt, cite="M&C §6.2.4, p. 258, Eq. (6.83c)") as t:
            T = self.sent_times(t, txt)
            self.play(s_.animate.set_value(1.0), run_time=3.0, rate_func=smooth)
            self.at(t, T[2][0])
            self.play(Indicate(ell, color=BAD, scale_factor=1.05), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(neg), run_time=1.0)

        key = VGroup(Text("bias term: grows the error", font_size=TX, color=BAD),
                     Text("and ties attitude to bias", font_size=TX, color=BAD)).arrange(DOWN, buff=0.15)
        self.fitw(key, RW - 0.2)
        key.move_to([RX, -1.9, 0])
        txt = ("The turning term only rotates the error. It never stretches it. The bias term grows it, and ties "
               "attitude and bias together.")
        with self.S(txt, cite="M&C §6.2.4, p. 258, Eqs. (6.83b)–(6.83c)", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.at(t, T[2][0])
            self.play(FadeIn(key), Indicate(neg, color=BAD, scale_factor=1.15), run_time=1.4)

    # ==================================================================
    # 3 · Update with a vector
    # ==================================================================
    def ch_update(self):
        hd = self.heading("3 · Update with a vector")
        c, R = np.array([LX, -0.15, 0]), 2.2
        circ = ok(Circle(radius=R, color=NC, stroke_width=5).move_to(c))
        cl = Text("unit vectors in B", font_size=TS, color=NC).move_to([LX, -2.85, 0])
        a_b, d_draw = 55, 9
        bm = ok(arrow2(c, self.pt(c, R, a_b + d_draw), MEAS, 8, 0.28))
        bm_l = MathTex(r"\mathbf b", font_size=MT, color=MEAS).move_to(self.pt(c, R, a_b + d_draw, 0.68) +
                                                                     0.42 * dirv(a_b + d_draw + 90))
        e1 = MathTex(r"\mathbf b = A(q_{\mathrm{true}})\,\mathbf r + \mathbf v", font_size=MT).move_to([RX, 2.0, 0])
        sens = Text("sun sensor, magnetometer", font_size=TS, color=NC).move_to([RX, 1.15, 0])
        txt = ("Now a measurement arrives. A sun sensor or a magnetometer gives a unit vector b, in the body frame. Its "
               "model is the true attitude matrix times the reference vector r, plus noise.")
        with self.S(txt, cite="M&C §6.2.2, p. 249, Eqs. (6.48a), (6.51a); §5.1, p. 184") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), Create(circ), FadeIn(cl)], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(bm), FadeIn(bm_l), FadeIn(sens), run_time=1.4)
            self.at(t, T[2][0])
            self.play(Write(e1), run_time=1.6)

        bh = ok(arrow2(c, self.pt(c, R, a_b), EST, 8, 0.28))
        bh_l = MathTex(r"\hat{\mathbf b}", font_size=MT, color=EST).move_to(self.pt(c, R, a_b, 1.0) +
                                                                          np.array([0.75, -0.25, 0]))
        res = ok(arrow2(self.pt(c, R, a_b), self.pt(c, R, a_b + d_draw), ERR, 6, 0.18))
        e2 = MathTex(r"\hat{\mathbf b} = A(\hat q^-)\,\mathbf r", font_size=MT, color=EST).move_to([RX, 0.3, 0])
        angl = MathTex(r"\angle(\mathbf b, \hat{\mathbf b}) = " + f"{ANG3:.1f}" + r"^\circ", font_size=MT,
                       color=ERR).move_to([RX, -0.9, 0])
        drawn = Text("angle drawn larger", font_size=TS, color=NC).move_to([RX, -1.75, 0])
        txt = ("The filter predicts b hat, the estimated attitude matrix times r. The residual is the small difference. "
               "Let's compute one. Here the two vectors are one degree apart.")
        with self.S(txt, cite="M&C §6.2.2, p. 249, Eq. (6.51b)") as t:
            T = self.sent_times(t, txt)
            self.swap([GrowArrow(bh), FadeIn(bh_l), Write(e2)], keep=[hd, circ, cl, bm, bm_l, e1], rt=1.2)
            self.at(t, T[1][0])
            self.play(GrowArrow(res), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(angl), FadeIn(drawn), run_time=1.0)

        lin = MathTex(r"\mathbf b - \hat{\mathbf b} \approx H_\theta\,\delta\boldsymbol\theta", font_size=MT,
                      color=ERR).move_to([RX, 2.0, 0])
        d7 = mchip(r"H_\theta\text{: derivation D7}", EST, 4.9, 0.95).move_to([RX, 0.85, 0])
        hrow = MathTex(r"H = [\,H_\theta\ \ 0_{3\times3}\,]", font_size=MT).move_to([RX, -0.35, 0])
        nob = Text("the bias does not enter", font_size=TX, color=EST).move_to([RX, -1.35, 0])
        self.fitw(nob, RW - 0.2)
        txt = ("To first order, the residual is linear in delta theta. You find the matrix, H theta, yourself in "
               "derivation D seven. The bias does not enter, so its block of H is zero.")
        with self.S(txt, cite="M&C §6.2.1.1, p. 241, Eq. (6.15); §6.2.4, p. 257, Table 6.3") as t:
            T = self.sent_times(t, txt)
            self.swap([Write(lin)], keep=[hd, circ, cl, bm, bm_l, bh, bh_l, res], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(d7), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Write(hrow), FadeIn(nob), run_time=1.4)

        u1 = MathTex(r"\Delta\hat{\mathbf x}^+ = K\,(\mathbf b - \hat{\mathbf b})", font_size=MT, color=ERR)
        u2 = MathTex(r"K = P^-H^T\,(HP^-H^T + R)^{-1}", font_size=MT)
        ups = VGroup(u1, u2).arrange(DOWN, buff=0.45)
        self.fitw(ups, RW - 0.2)
        ups.move_to([RX, 0.9, 0])
        prior = MathTex(r"\Delta\hat{\mathbf x}^- = 0", font_size=MT, color=NC).move_to([RX, -1.0, 0])
        txt = ("The update is the one you know from lesson one. With a zero prior error state, the correction is just "
               "K times the residual.")
        with self.S(txt, cite="M&C §6.2.1.2, p. 243, Eq. (6.24); §6.2.4, p. 257, Table 6.3") as t:
            T = self.sent_times(t, txt)
            self.swap([Write(u2)], keep=[hd, circ, cl, bm, bm_l, bh, bh_l, res], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(prior), run_time=0.8)
            self.play(Write(u1), run_time=1.4)

        # the trap: R = sigma^2 I3 for a unit vector
        tip = self.pt(c, R, a_b + d_draw)
        disc = ok(Ellipse(width=1.0, height=0.36, color=MEAS, stroke_width=6).rotate((a_b + d_draw - 90) * D2R)
                  .move_to(tip))
        rr = MathTex(r"R = \sigma^2 I_3", font_size=MT, color=WHITE).move_to([RX, 2.0, 0])
        two = VGroup(Text("a unit vector:", font_size=TX, color=MEAS),
                     Text("2 degrees of freedom", font_size=TX, color=MEAS)).arrange(DOWN, buff=0.12).move_to([RX, 0.95, 0])
        self.fitw(two, RW - 0.2)
        qmm = Text("the exact model is singular", font_size=TX, color=BAD).move_to([RX, -0.15, 0])
        self.fitw(qmm, RW - 0.2)
        txt = ("Here is a trap. The noise model R is sigma squared times the identity, in three dimensions. But a unit "
               "vector has only two degrees of freedom. The physically correct model is singular, and the filter "
               "could not invert it.")
        with self.S(txt, cite="M&C §6.2.2, p. 249; §6.2.3, p. 254; §5.1, p. 184") as t:
            T = self.sent_times(t, txt)
            self.swap([Write(rr)], keep=[hd, circ, cl, bm, bm_l, bh, bh_l, res], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(two), Create(disc), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(qmm), run_time=1.0)

        acr = Text("2 components across", font_size=TX, color=MEAS)
        bh = MathTex(r"\hat{\mathbf b}", font_size=MS, color=MEAS).next_to(acr, RIGHT, buff=0.15)
        bh.align_to(acr[-1], DOWN)
        shu = VGroup(Text("Shuster: same filter as", font_size=TX, color=WHITE),
                     VGroup(acr, bh)).arrange(DOWN, buff=0.15)
        self.fitw(shu, RW - 0.2)
        shu.move_to([RX, -1.35, 0])
        txt = ("Shuster found a way out. With sigma squared times the identity, you get the same filter as one that "
               "measures only the two components across b hat.")
        with self.S(txt, cite="M&C §6.2.3, pp. 254–256, Eqs. (6.67), (6.81)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(shu), run_time=1.2)
            self.at(t, T[1][0])
            self.play(Indicate(disc, color=MEAS, scale_factor=1.2), run_time=1.2)

        qq = VGroup(Text("one vector:", font_size=TX, color=EST),
                    Text("how many components?", font_size=TX, color=EST)).arrange(DOWN, buff=0.12)
        self.fitw(qq, RW - 0.2)
        qq.move_to([RX, 1.3, 0])
        txt = "Time for a quick check. One vector arrives. How many components of information does it bring?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(qq)], keep=[hd, circ, cl, bm, bm_l, bh, bh_l, res, disc], rt=1.0)
        self.wait(QPAUSE)

        ans = Text("two: across the vector", font_size=40, color=MEAS).move_to([RX, 0.1, 0])
        self.fitw(ans, RW - 0.2)
        none = Text("about itself: nothing", font_size=TX, color=BAD).move_to([RX, -1.0, 0])
        axis_line = dashed(c, self.pt(c, R, a_b + d_draw, 1.35), BAD, 5)
        txt = ("Two, the components across the vector. About the vector itself it says nothing, just as in lesson "
               "three.")
        with self.S(txt, cite="M&C §6.2.3, p. 256, Eq. (6.81); §5.5.2, p. 207", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(FadeIn(ans), Indicate(disc, color=MEAS, scale_factor=1.25), run_time=1.4)
            self.at(t, T[1][0])
            self.play(Create(axis_line), FadeIn(none), run_time=1.2)

    # ==================================================================
    # 4 · The reset
    # ==================================================================
    def ch_reset(self):
        hd = self.heading("4 · The reset")
        # bars of the first update of the simulated run (deg and deg/s, scaled for display)
        vals = np.concatenate([DX0[:3] / np.abs(DX0[:3]).max() * 1.6, DX0[3:] / np.abs(DX0[3:]).max() * 1.6])
        assert np.abs(vals).max() < 1.9 and np.abs(vals).min() > 0.05
        y0b = -0.4
        bx0 = LX - 2.25
        k = ValueTracker(1.0)

        def bars_now():
            g = VGroup()
            for i, v in enumerate(vals):
                x = bx0 + 0.8 * i
                h = v * k.get_value()
                g.add(ok(Rectangle(width=0.5, height=max(abs(h), 0.02), stroke_width=4, color=ERR if i < 3 else EST,
                                   fill_color=ERR if i < 3 else EST, fill_opacity=0.75)
                         .move_to([x + 0.25, y0b + h / 2, 0])))
            return g
        bars = always_redraw(bars_now)
        base = ok(Line([bx0 - 0.3, y0b, 0], [bx0 + 4.8, y0b, 0], color=NC, stroke_width=4))
        bl = VGroup(MathTex(r"\delta\hat{\boldsymbol\theta}^+", font_size=MS, color=ERR).move_to([bx0 + 1.05, -2.6, 0]),
                    MathTex(r"\Delta\hat{\boldsymbol\beta}^+", font_size=MS, color=EST).move_to([bx0 + 3.45, -2.6, 0]))
        # the global estimate: attitude arrow and bias marker
        oc = np.array([RX - 1.4, 0.9, 0])
        ang = ValueTracker(35.0)
        att = always_redraw(lambda: ok(arrow2(oc, oc + 1.5 * dirv(ang.get_value()), EST, 8, 0.28)))
        ring = ok(Circle(radius=1.75, color=NC, stroke_width=4).move_to(oc))
        al = MathTex(r"\hat q", font_size=MT, color=EST).move_to(oc + np.array([-1.3, 1.55, 0]))
        bxl, bxr, by = RX - 2.4, RX + 2.6, -2.2
        bline = ok(Line([bxl, by, 0], [bxr, by, 0], color=NC, stroke_width=4))
        sgn = np.sign(DX0[3:].sum())                       # the marker moves the way the bias correction points
        assert np.all(np.sign(DX0[3:]) == sgn)
        b_start = RX + 0.9 if sgn < 0 else RX - 1.0
        bpos = ValueTracker(b_start)
        bmark = always_redraw(lambda: ok(Triangle(color=EST, fill_color=EST, fill_opacity=1, stroke_width=4)
                                         .scale(0.2).rotate(PI).move_to([bpos.get_value(), by + 0.25, 0])))
        bml = MathTex(r"\hat{\boldsymbol\beta}", font_size=MT, color=EST).move_to([bxr - 0.1, by + 0.65, 0])
        txt = ("After the update, the correction sits in the error state. The reset moves it into the global "
               "estimate, and sets the error state back to zero.")
        with self.S(txt, cite="M&C §6.2.1, p. 240; §6.2.1.2, pp. 242–243, Eq. (6.23)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(base), FadeIn(bars), FadeIn(bl), FadeIn(ring), FadeIn(att), FadeIn(al),
                       FadeIn(bline), FadeIn(bmark), FadeIn(bml)], rt=1.2)
            self.at(t, T[1][0])
            self.play(k.animate.set_value(0.0), ang.animate.set_value(50.0), bpos.animate.set_value(b_start + sgn * 1.9),
                      run_time=2.6)

        r1 = MathTex(r"\hat q^+ = \delta q(\delta\hat{\boldsymbol\theta}^+) \otimes \hat q^-", font_size=MT)
        r2 = MathTex(r"\hat{\boldsymbol\beta}^+ = \hat{\boldsymbol\beta}^- + \Delta\hat{\boldsymbol\beta}^+",
                     font_size=MT, color=EST)
        r3 = MathTex(r"\Delta\hat{\mathbf x} \leftarrow 0", font_size=MT, color=ERR)
        rs = VGroup(r1, r2, r3).arrange(DOWN, buff=0.4)
        self.fitw(rs, CX1 - CX0 - 0.6)
        rs.move_to([0, 1.2, 0])
        txt = ("In symbols, the attitude gets the small rotation, multiplied on the left. The bias simply adds its "
               "correction. Then the error state is zero again.")
        with self.S(txt, cite="M&C §6.2.1.2, p. 242, Eqs. (6.23a), (6.23b); p. 243") as t:
            T = self.sent_times(t, txt)
            self.swap([Write(r1)], keep=[hd], rt=1.4)
            self.at(t, T[1][0])
            self.play(Write(r2), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Write(r3), run_time=1.0)

        nrm = MathTex(r"\delta q = \begin{bmatrix} \delta\hat{\boldsymbol\theta}^+/2 \\ 1 \end{bmatrix}"
                      r"\ \to\ \text{normalize}", font_size=MT, color=ERR).move_to([0, -1.55, 0])
        self.fitw(nrm, CX1 - CX0 - 0.6)
        txt = ("Build delta q from delta theta over two and a one, then normalize. That keeps the estimate a unit "
               "quaternion.")
        with self.S(txt, cite="M&C §6.2.1.2, p. 243, Eqs. (6.27)–(6.28)") as t:
            self.play(Write(nrm), run_time=1.6)

        side = VGroup(MathTex(r"\delta q \otimes \hat q:\ \ \text{error in body axes}", font_size=MS, color=MEAS),
                      MathTex(r"\hat q \otimes \delta q':\ \ \text{error in the reference frame}", font_size=MS,
                              color=NC)).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.fitw(side, CX1 - CX0 - 0.6)
        side.move_to([0, 0.6, 0])
        txt = ("Mind the side. Delta q on the left matches an error in body axes, the form this course uses. On the "
               "right, it would define the error in the reference frame.")
        with self.S(txt, cite="M&C §6.1.3, p. 239, Eq. (6.11)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(side[0])], keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(side[1]), run_time=1.2)

        # quick check: does the reset change P?
        oc2 = np.array([LX, 0.35, 0])
        ang2 = ValueTracker(30.0)
        att2 = always_redraw(lambda: ok(arrow2(oc2, oc2 + 1.6 * dirv(ang2.get_value()), EST, 8, 0.28)))
        ring2 = ok(Circle(radius=1.85, color=NC, stroke_width=4).move_to(oc2))
        Pe = cov_ellipse(np.array([[0.5, 0.18], [0.18, 0.22]]), [RX, 0.0, 0], 2.0, ERR, 7)
        Pl = MathTex(r"P", font_size=MT, color=ERR).move_to([RX, 1.9, 0])
        qq = Text("does the reset change P?", font_size=TX, color=EST).move_to([0, -2.4, 0])
        txt = "Time for a quick check. The reset turns the estimate. Does it also change the covariance P?"
        with self.S(txt, tone="question") as t:
            T = self.sent_times(t, txt, "question")
            self.swap([FadeIn(ring2), FadeIn(att2), FadeIn(Pe), FadeIn(Pl), FadeIn(qq)], keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(ang2.animate.set_value(42.0), run_time=1.4)
        self.wait(QPAUSE)

        ans = VGroup(Text("no, in the book's argument:", font_size=TX, color=MEAS),
                     Text("the update has zero mean", font_size=TX, color=MEAS)).arrange(DOWN, buff=0.15)
        self.fitw(ans, CX1 - CX0 - 0.4)
        ans.move_to([0, -2.3, 0])
        agree = Text("(not everyone agrees)", font_size=TS, color=NC).move_to([RX, -1.25, 0])
        txt = ("In the book's argument, no. The update has zero mean, so on average the reset adds no rotation. The "
               "book also notes that not everyone agrees.")
        with self.S(txt, cite="M&C §6.2.1.2, p. 243 and footnote 4", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(FadeOut(qq), FadeIn(ans), Indicate(Pe, color=MEAS, scale_factor=1.05), run_time=1.4)
            self.at(t, T[2][0])
            self.play(FadeIn(agree), run_time=1.0)

        # the loop of three steps
        cyc = VGroup(chip("propagate", EST, 3.0, 0.95), chip("update", MEAS, 3.0, 0.95),
                     chip("reset", ERR, 3.0, 0.95)).arrange(RIGHT, buff=1.0).move_to([0, 1.0, 0])
        ca = VGroup(ok(arrow2(cyc[0].get_right() + 0.08 * RIGHT, cyc[1].get_left() - 0.08 * RIGHT, NC, 6, 0.22)),
                    ok(arrow2(cyc[1].get_right() + 0.08 * RIGHT, cyc[2].get_left() - 0.08 * RIGHT, NC, 6, 0.22)))
        back = ok(CurvedArrow(cyc[2].get_bottom() + 0.1 * DOWN, cyc[0].get_bottom() + 0.1 * DOWN, angle=-1.2,
                              color=NC, stroke_width=6, tip_length=0.22))
        two_v = VGroup(Text("two vectors: update with one,", font_size=TX, color=WHITE),
                       Text("reset, then take the next", font_size=TX, color=WHITE)).arrange(DOWN, buff=0.15)
        self.fitw(two_v, CX1 - CX0 - 0.4)
        two_v.move_to([0, -2.35, 0])
        txt = ("So the MEKF runs a loop of three steps. Propagate, update, reset. With two vectors, the notebook "
               "updates with one, resets, then takes the next.")
        with self.S(txt, cite="M&C §6.2.1, p. 240; §6.2.1.2, p. 243, Eq. (6.24)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(cyc[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(ca[0]), FadeIn(cyc[1]), run_time=0.8)
            self.play(GrowArrow(ca[1]), FadeIn(cyc[2]), run_time=0.8)
            self.play(Create(back), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(two_v), run_time=1.0)

    # ==================================================================
    # 5 · Is it working?
    # ==================================================================
    def ch_check(self):
        hd = self.heading("5 · Is it working?")
        p = self.sim_plots()
        setup = VGroup(Text("simulated · 2 vectors at 1 Hz", font_size=TS, color=NC),
                       Text(f"biased gyro at 10 Hz · start {START_DEG:.0f}° off", font_size=TS, color=NC)).arrange(DOWN, buff=0.12)
        self.fitw(setup, CX1 - CX0 - 0.3)
        setup.move_to([0, -1.6, 0])
        txt = ("Does it work? Let's simulate one run. Two vector sensors once per second, a biased gyro ten times per "
               "second, and a start about seven degrees off.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(setup)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(p["ax_t"]), FadeIn(p["lab_t"]), run_time=1.0)

        txt = ("Here is one attitude error, with its three sigma bounds. It stays inside, and the bounds shrink as the "
               "measurements arrive.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([Create(p["env"]), FadeIn(p["lab_s"])], keep=[hd, p["ax_t"], p["lab_t"]], rt=1.6)
            self.play(Create(p["err"]), run_time=2.0)
            self.at(t, T[1][0])
            self.play(Indicate(p["env"], color=ERR, scale_factor=1.03), run_time=1.2)

        qq = MathTex(r"\text{the bias is not in } H.\ \ \text{Found?}", font_size=MS, color=EST).move_to([0, -1.6, 0])
        self.fitw(qq, CX1 - CX0 - 0.6)
        txt = "Before I show it. The bias never appears in H. Can the filter still find it?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(qq)], keep=[hd, p["ax_t"], p["lab_t"], p["env"], p["err"], p["lab_s"]], rt=1.0)
        self.wait(PAUSE)

        txt = ("The filter finds it. The three bias estimates start at zero, and come close to the true values in "
               "less than twenty seconds.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(p["ax_b"]), FadeIn(p["lab_b"]), FadeIn(p["truth"]), FadeIn(p["tl"])],
                      keep=[hd, p["ax_t"], p["lab_t"], p["env"], p["err"], p["lab_s"]], rt=1.0)
            self.play(Create(p["est"]), run_time=2.4)
            self.bring_to_front(p["truth"], p["tl"])          # dashed truth stays visible on top
            self.at(t, T[1][0])
            xs = p["x0"] + p["kx"] * T_SET
            mark = dashed([xs, -2.9, 0], [xs, -0.85, 0], MEAS, 5)
            self.play(Create(mark), run_time=1.0)

        kb = MathTex(r"K_\beta = P^-_{\beta\theta}\,H_\theta^T\,(HP^-H^T + R)^{-1}", font_size=MT, color=EST)
        kb_l = Text("the link from chapter 2", font_size=TX, color=BAD)
        grp = VGroup(kb, kb_l).arrange(DOWN, buff=0.35)
        box = ok(SurroundingRectangle(grp, color=EST, buff=0.3, stroke_width=5, fill_color=BG, fill_opacity=1))
        VGroup(box, grp).move_to([0.6, 0.6, 0])
        txt = ("The path is the correlation from chapter two. The bias rows of K are P beta theta, times H theta "
               "transpose, times the same inverse as before. Propagation built that link, and the update uses it.")
        with self.S(txt, cite="M&C §6.2.4, p. 257, Table 6.3 (gain with H = [Hθ 0])", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(FadeIn(box), run_time=0.6)
            self.at(t, T[1][0])
            self.play(Write(kb), run_time=1.6)
            self.at(t, T[2][0])
            self.play(FadeIn(kb_l), run_time=1.0)

        # NEES over fifteen runs
        x0, x1 = CX0 + 0.8, CX1 - 1.6
        y0, ky = -2.7, 0.42
        kx = (x1 - x0) / TT[-1]
        assert ky * NEES_MC.max() < 4.9
        ax, labs = self.plot_axes(x0, x1, y0, y0 + 4.9, y0, MathTex(r"200\ \mathrm{s}", font_size=MS, color=NC),
                                  MathTex(r"\bar\epsilon\ \ (\text{average NEES, 15 runs})", font_size=MS, color=WHITE))
        bandr = ok(Rectangle(width=x1 - x0, height=ky * (BAND[1] - BAND[0]), stroke_width=0, fill_color=MEAS,
                             fill_opacity=0.25).move_to([(x0 + x1) / 2, y0 + ky * (BAND[0] + BAND[1]) / 2, 0]))
        six = dashed([x0, y0 + ky * 6, 0], [x1, y0 + ky * 6, 0], MEAS, 5)
        sixl = MathTex("6", font_size=MS, color=MEAS).move_to([x0 - 0.35, y0 + ky * 6, 0])
        st = 5
        curve = polyline([[x0 + kx * t_, y0 + ky * v, 0] for t_, v in zip(TT[::st], NEES_MC[::st])], WHITE, 4)
        nf = MathTex(r"\epsilon = \mathbf e^T P^{-1} \mathbf e", font_size=MT, color=WHITE).move_to([3.4, 1.85, 0])
        txt = ("One run can be lucky. In simulation you know the truth, so use the NEES test of lesson one. Score the "
               "six errors against P, and average over fifteen runs. A consistent filter averages about six.")
        with self.S(txt, cite="Chen et al. 2023, §III.A–B, pp. 6–7, Eqs. (7), (11), (12)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ax), FadeIn(labs)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Write(nf), run_time=1.4)
            self.at(t, T[3][0])
            self.play(Create(six), FadeIn(sixl), run_time=1.0)

        bl = VGroup(Text("95 %", font_size=TS, color=MEAS), Text("band", font_size=TS, color=MEAS)
                    ).arrange(DOWN, buff=0.1).move_to([x1 + 0.75, y0 + ky * (BAND[0] + BAND[1]) / 2, 0])
        txt = ("Here it is. The average stays near six, and inside the band most of the time. That is what a "
               "consistent filter looks like.")
        with self.S(txt, cite="Chen et al. 2023, §III.B, p. 7, Eq. (14)", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(FadeIn(bandr), FadeIn(bl), run_time=0.8)
            self.play(Create(curve), run_time=2.4)

    # ==================================================================
    # Recap
    # ==================================================================
    def thumbs(self):
        cw = (CX1 - CX0) / 3
        ch = (CY1 - CY0) / 2
        cells = [(CX0 + cw * i, CY1 - ch) for i in range(3)] + \
                [(CX0 + cw * (i + 0.5), CY1 - 2 * ch) for i in range(2)]
        out = []

        def mid(i):
            x0, y0 = cells[i]
            return np.array([x0 + cw / 2, y0 + 1.75, 0])

        def cap(i, mob):
            x0, y0 = cells[i]
            self.fitw(mob, cw - 0.2)
            return mob.move_to([x0 + cw / 2, y0 + 0.35, 0])
        # 1: the split on the circle
        c = mid(0) + 0.1 * UP
        R = 0.95
        g = VGroup(ok(Circle(radius=R, color=NC, stroke_width=4).move_to(c)),
                   Dot(c + R * dirv(40), radius=0.09, color=EST),
                   ok(Arc(radius=R, start_angle=40 * D2R, angle=25 * D2R, arc_center=c, color=ERR, stroke_width=8)),
                   Dot(c + R * dirv(65), radius=0.09, color=TRUE_C))
        out.append(VGroup(g, cap(0, MathTex(r"q = \delta q(\delta\boldsymbol\theta)\otimes\hat q", font_size=MS))))
        # 2: the tilted cloud
        c = mid(1) + 0.15 * UP
        e = cov_ellipse(C_AFTER * 0.18, c, 2.0, ERR, 6)
        g = VGroup(ok(Line(c + 1.4 * LEFT, c + 1.4 * RIGHT, color=NC, stroke_width=4)),
                   ok(Line(c + 0.95 * DOWN, c + 0.95 * UP, color=NC, stroke_width=4)), e)
        out.append(VGroup(g, cap(1, MathTex(r"P_{\theta\beta} < 0", font_size=MS, color=BAD))))
        # 3: the residual
        c = mid(2) + np.array([-0.4, -0.9, 0])
        g = VGroup(ok(arrow2(c, c + 1.7 * dirv(60), EST, 6, 0.2)), ok(arrow2(c, c + 1.7 * dirv(75), MEAS, 6, 0.2)),
                   ok(arrow2(c + 1.7 * dirv(60), c + 1.7 * dirv(75), ERR, 5, 0.14)))
        out.append(VGroup(g, cap(2, MathTex(r"\mathbf b - \hat{\mathbf b} \approx H_\theta\,\delta\boldsymbol\theta",
                                            font_size=MS, color=ERR))))
        # 4: the reset
        c = mid(3) + 0.55 * DOWN
        g = VGroup(ok(Line(c + 1.3 * LEFT, c + 1.3 * RIGHT, color=NC, stroke_width=4)),
                   *[ok(Rectangle(width=0.3, height=h, stroke_width=4, color=ERR if i < 3 else EST,
                                  fill_color=ERR if i < 3 else EST, fill_opacity=0.75)
                        .move_to(c + np.array([-1.0 + 0.4 * i, h / 2, 0]))) for i, h in
                     enumerate([0.9, 0.6, 0.75, 0.5, 0.8, 0.4])])
        out.append(VGroup(g, cap(3, Text("fold in, then zero", font_size=TS))))
        # 5: the NEES band
        c = mid(4) + np.array([-1.6, -0.75, 0])
        kx5, ky5 = 3.2 / TT[-1], 0.16
        g = VGroup(ok(Rectangle(width=3.2, height=ky5 * (BAND[1] - BAND[0]), stroke_width=0, fill_color=MEAS,
                                fill_opacity=0.3).move_to(c + np.array([1.6, ky5 * (BAND[0] + BAND[1]) / 2, 0]))),
                   polyline([c + np.array([kx5 * t_, ky5 * v, 0]) for t_, v in zip(TT[::20], NEES_MC[::20])],
                            WHITE, 4),
                   ok(Line(c, c + 3.3 * RIGHT, color=NC, stroke_width=4)))
        out.append(VGroup(g, cap(4, Text("average NEES ≈ 6", font_size=TS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("The estimate is a full unit quaternion, and three small angles carry the error. A bias error drags "
               "the attitude error, so the two become correlated. And a vector measurement sees only delta theta. "
               "The reset folds the correction into the estimate, and sets the error state to zero. And with truth in "
               "a simulation, an average NEES near six is the sign of a consistent filter.")
        with self.S(txt, cite="M&C Eqs. (6.11), (6.82), (6.23), p. 249; Chen et al. 2023, Eq. (11)",
                    tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][0], color=EST, scale_factor=1.05), run_time=0.9)
            for k in range(1, 5):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=EST),
                     Text("derive D6 and D7 on paper first", font_size=TX, color=GREY_B),
                     Text("three functions  ·  gnclab check m06.L4", font_size=TX, color=GREY_B),
                     Text("then predict the one-sensor run", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        for k in (1, 2, 3):
            self.fitw(nxt[k], CX1 - CX0 - 0.3)
        txt = ("Next, open the lesson notebook. Derive D six and D seven on paper first. Then write the three "
               "functions, and run the lesson check. Before you run the one sensor experiment, write down what you expect first.")
        with self.S(txt) as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
