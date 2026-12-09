"""m06.L3 - Static attitude determination (animated lecture).

Built on the approved M01 lectures and M06 L2 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M06):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy from the same values the narration uses
  (asserted below): the information count of one and two unit vectors, the RMS error of two
  thousand simulated Sun-and-field snapshots with either vector first, the 9 : 1 weight ratio,
  the planar loss curve of the Wahba sketch, the eigenvalues of K for one snapshot and for two
  parallel vectors, the attitude error of the q-method answer, and the long-to-short ratio of the
  two-vector error ellipse (predicted and from two thousand simulated snapshots);
- after every animation a layout check reports content outside the grid, text below the phone
  minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m06.py, lesson m06 L3): the lecture never shows or says how A follows
from the two triads (the lesson's "find A from M_b and M_r yourself"); in this file the TRIAD
answer is computed with scipy's align_vectors with an infinite primary weight (its docstring) and
checked against the TRIAD properties (A r1 = b1, best fit of the second vector about b1). It never
shows the components or signs of z in Davenport's K (the lesson's exercise; drill g_K_parts); in
this file K is computed from its defining property q^T K q = tr(A(q) B^T) (polarization), not
from a formula for z. It never relates the minimum loss to the largest eigenvalue (drill
g_wahba_loss): the eigenvalue bars carry no numbers. It shows no per-axis error of two
perpendicular vectors and no error about the axis normal to both (derivation D5, drill
g_two_vectors): the two-vector picture shows only the error ellipse for rotations about axes in
the plane of the two vectors, without sigma values, and only the long-to-short ratio at twenty
degrees (equal noise). It does not answer the "Check yourself" questions as asked (which vector
first and why is the lesson's own text; the smallest eigenvalue is not discussed; the 10-degree
Sun-magnetometer case is not shown).

Course conventions (lesson m06 L3): b_i ~ A r_i, A = A_BN, b_i in B, r_i in N, unit vectors;
L(A) = 1/2 sum w_i |b_i - A r_i|^2 with A^T A = I, det A = 1; w_i = 1/sigma_i^2; B = sum w_i b_i r_i^T;
gain tr(A B^T) = q^T K q (scalar-last quaternion); P = [sum sigma_i^-2 (I - b_i b_i^T)]^-1 in body axes.
Every cited narration block is listed in L3_wahba.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.spatial.transform import Rotation as Rot

from gnclab.lecture_anim import (GAP, QUESTION_PAUSE, SENTENCE_PAUSE, TONES, LectureScene, agenda,
                                 col_vector, course_map)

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
SUNC = YELLOW                     # the Sun vector, the first vector, highlights
MAGC = GREEN                      # the magnetic field vector, the second vector
BODY = "#58c4dd"                  # measurements and things in body axes (b_i, body triad, estimates)
REF = GREY_B                      # reference vectors (r_i, reference triad), axes, captions
ERR = RED                         # misfits, errors, warnings
NC = GREY_B

MT = 48
MS = 44
TX = 32
TS = 30
SW = 7

PAUSE = 1.5                       # prediction pause (intended silence)
QPAUSE = 2.5                      # quick-check pause (intended silence)
D2R = np.pi / 180


# ----------------------------------------------------------------------------
# numbers (numpy only); narration and screen use exactly these
# ----------------------------------------------------------------------------
def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def skew(a):
    return np.array([[0.0, -a[2], a[1]], [a[2], 0.0, -a[0]], [-a[1], a[0], 0.0]])


def A_axis(e, phi):
    """Passive attitude matrix of a turn phi about the unit axis e (M&C Eq. 2.108)."""
    e = unit(e)
    return np.cos(phi) * np.eye(3) - np.sin(phi) * skew(e) + (1 - np.cos(phi)) * np.outer(e, e)


def A_of_q(q):
    """M&C Eq. (2.125), first line (scalar-last quaternion)."""
    v, s = np.asarray(q[:3], float), float(q[3])
    return (s * s - v @ v) * np.eye(3) - 2 * s * skew(v) + 2 * np.outer(v, v)


def q_of_axis(e, phi):
    return np.concatenate([unit(e) * np.sin(phi / 2), [np.cos(phi / 2)]])


_qc = q_of_axis([1, -2, 2], 0.7)
assert np.allclose(A_of_q(_qc), A_axis([1, -2, 2], 0.7))


def profile_B(bs, rs, ws):
    return sum(w * np.outer(b, r) for b, r, w in zip(bs, rs, ws))


def K_from_gain(B):
    """The symmetric 4x4 matrix with q^T K q = tr(A(q) B^T) for every q, by polarization of that
    quadratic form (the defining property of Davenport's K, M&C Eqs. 5.16-5.17)."""
    f = lambda q: np.trace(A_of_q(q) @ B.T)
    E = np.eye(4)
    K = np.zeros((4, 4))
    for i in range(4):
        K[i, i] = f(E[i])
    for i in range(4):
        for j in range(i + 1, 4):
            K[i, j] = K[j, i] = 0.5 * (f(E[i] + E[j]) - K[i, i] - K[j, j])
    return K


_rngk = np.random.default_rng(4)
_Bk = _rngk.normal(size=(3, 3))
_Kk = K_from_gain(_Bk)
for _ in range(5):
    _q = unit(_rngk.normal(size=4))
    assert abs(_q @ _Kk @ _q - np.trace(A_of_q(_q) @ _Bk.T)) < 1e-12
assert abs(np.trace(_Kk)) < 1e-12                                   # K is traceless (M&C p. 187)
assert np.allclose(_Kk[:3, :3], _Bk + _Bk.T - np.trace(_Bk) * np.eye(3))   # the block shown on screen


def q_method(bs, rs, ws):
    K = K_from_gain(profile_B(bs, rs, ws))
    lam, V = np.linalg.eigh(K)
    q = V[:, -1] * np.sign(V[3, -1])
    return A_of_q(q), lam, q, K


def triad(b1, b2, r1, r2):
    """TRIAD answer from scipy's align_vectors with an infinite primary weight (docstring, scipy 1.18):
    a = body vectors, b = reference vectors, so as_matrix() is A_BN (lesson m06 L3)."""
    R, _ = Rot.align_vectors(np.array([b1, b2]), np.array([r1, r2]), weights=[np.inf, 1.0])
    return R.as_matrix()


def err_deg(A, At):
    E = A @ At.T
    return np.degrees(np.arccos(np.clip((np.trace(E) - 1) / 2, -1, 1)))


def dtheta(A, At):
    """Small error rotation vector in body axes: A = (I - [dtheta x]) At."""
    E = A @ At.T
    return 0.5 * np.array([E[1, 2] - E[2, 1], E[2, 0] - E[0, 2], E[0, 1] - E[1, 0]])


def noisy(b, s, rng):
    """QUEST measurement model: small noise perpendicular to b, sigma s per axis."""
    n = s * rng.standard_normal(3)
    n -= (n @ b) * b
    return unit(b + n)


# the Sun-and-field example (reference vectors in N, a true attitude)
R1 = unit([1.0, 0.3, 0.2])                     # Sun, in N
R2 = unit([0.2, 1.0, -0.5])                    # magnetic field, in N
ANG12 = np.degrees(np.arccos(R1 @ R2))
assert 60 < ANG12 < 80
A_TRUE = A_axis([1, 2, 3], 40 * D2R)
B1T, B2T = A_TRUE @ R1, A_TRUE @ R2
S_SUN, S_MAG = 0.1 * D2R, 1.0 * D2R            # 0.1 deg and 1 deg per axis

# TRIAD properties (checked on one noisy pair, not shown)
_rng0 = np.random.default_rng(7)
_b1, _b2 = noisy(B1T, S_SUN, _rng0), noisy(B2T, S_MAG, _rng0)
_At = triad(_b1, _b2, R1, R2)
assert np.allclose(_At @ _At.T, np.eye(3)) and np.linalg.det(_At) > 0
assert np.allclose(_At @ R1, _b1, atol=1e-9)                      # the first vector is matched exactly
_scan = [np.linalg.norm(_b2 - A_axis(_b1, a) @ _At @ R2) for a in np.linspace(-0.2, 0.2, 401)]
assert np.argmin(_scan) == 200                                    # best fit of the second vector about b1

# chapter 2: two thousand snapshots, Sun first versus field first
NMC = 2000
_rng2 = np.random.default_rng(1)
_e_sf, _e_mf, _e_q = [], [], []
for _ in range(NMC):
    b1, b2 = noisy(B1T, S_SUN, _rng2), noisy(B2T, S_MAG, _rng2)
    _e_sf.append(err_deg(triad(b1, b2, R1, R2), A_TRUE))
    _e_mf.append(err_deg(triad(b2, b1, R2, R1), A_TRUE))
RMS_SF = float(np.sqrt(np.mean(np.square(_e_sf))))
RMS_MF = float(np.sqrt(np.mean(np.square(_e_mf))))
assert f"{RMS_SF:.1f}" == "1.0" and f"{RMS_MF:.1f}" == "1.5", (RMS_SF, RMS_MF)

# chapter 3: weights 1/sigma^2; three times the noise -> one ninth of the weight
W_RATIO = (1 / 1.0 ** 2) / (1 / 3.0 ** 2)
assert abs(W_RATIO - 9) < 1e-12

# chapter 3: the planar sketch of Wahba's problem (three pairs, equal weights)
PHI_T = 40.0                                   # true turn of the sketch, degrees
REF_ANG = np.array([15.0, 105.0, 215.0])       # reference directions (degrees)
MEAS_ANG = REF_ANG + PHI_T + np.array([4.0, -3.0, 2.5])   # measured directions with small errors
PHIS = np.linspace(0.0, 80.0, 161)


def loss2(phi):
    """1/2 sum |b_i - R(phi) r_i|^2 for unit vectors in the plane."""
    d = np.radians(MEAS_ANG - (REF_ANG + phi))
    return 0.5 * np.sum((np.cos(d) - 1) ** 2 + np.sin(d) ** 2)


LOSS = np.array([loss2(p) for p in PHIS])
PHI_BEST = float(PHIS[np.argmin(LOSS)])
assert abs(PHI_BEST - (PHI_T + 1.0)) < 1.0 and LOSS[0] > 5 * LOSS.min() and LOSS[-1] > 5 * LOSS.min()

# chapter 4: the 2-D sketch of a quadratic form on the unit circle
K2 = np.array([[1.6, 0.55], [0.55, 0.7]])
_l2, _v2 = np.linalg.eigh(K2)
EIG2_ANG = float(np.degrees(np.arctan2(_v2[1, -1], _v2[0, -1]))) % 180
_ph = np.radians(np.linspace(0, 180, 3601))
_f2 = [np.array([np.cos(p), np.sin(p)]) @ K2 @ np.array([np.cos(p), np.sin(p)]) for p in _ph]
assert abs(np.degrees(_ph[int(np.argmax(_f2))]) - EIG2_ANG) < 0.1 and abs(max(_f2) - _l2[-1]) < 1e-6

# chapter 4: one snapshot with three vectors (Sun, field, one star), solved by the q method
# (weights 1/sigma^2, scaled to sum 1; M&C p. 207 allows any common scale c)
R3 = unit([-0.3, 0.4, 0.85])                   # a star, in N
S_STAR = 0.2 * D2R
SIG4 = (0.1, 1.0, 0.2)                         # degrees, shown on screen
assert np.allclose(np.radians(SIG4), [S_SUN, S_MAG, S_STAR])
_rng4 = np.random.default_rng(11)
SNAP_B = [noisy(B1T, S_SUN, _rng4), noisy(B2T, S_MAG, _rng4), noisy(A_TRUE @ R3, S_STAR, _rng4)]
_w = 1 / np.radians(SIG4) ** 2
W4 = _w / _w.sum()
A4, LAM4, Q4, K4 = q_method(SNAP_B, [R1, R2, R3], W4)
Q_TRUE = Rot.from_matrix(A_TRUE.T).as_quat()      # scipy: active rotation = conjugate of the M&C q
Q_TRUE = Q_TRUE * np.sign(Q_TRUE[3])
assert np.allclose(A_of_q(Q_TRUE), A_TRUE)
ERR4 = err_deg(A4, A_TRUE)
assert f"{ERR4:.1f}" == "0.1", ERR4
assert np.all(np.diff(LAM4) > 0.3)                                # four distinct bars
_R4, _ = Rot.align_vectors(np.array(SNAP_B), np.array([R1, R2, R3]), weights=W4)
assert np.allclose(_R4.as_matrix(), A4, atol=1e-9)                # scipy solves the same Wahba problem
Q4S = [f"{x:.2f}" for x in Q4]
QTS = [f"{x:.2f}" for x in Q_TRUE]
# parallel vectors: the two largest eigenvalues tie
LAM_PAR = np.linalg.eigvalsh(K_from_gain(profile_B([B1T, B1T], [R1, R1], [0.5, 0.5])))
assert abs(LAM_PAR[-1] - LAM_PAR[-2]) < 1e-12 and LAM_PAR[-2] - LAM_PAR[-3] > 0.5

# chapter 5: two vectors with equal noise in the x-y plane, at +-theta/2 about the x axis
SIG5 = 1.0 * D2R


def cov2(theta_deg, s=SIG5):
    h = np.radians(theta_deg) / 2
    bs = [np.array([np.cos(h), np.sin(h), 0.0]), np.array([np.cos(h), -np.sin(h), 0.0])]
    F = sum(s ** -2 * (np.eye(3) - np.outer(b, b)) for b in bs)      # M&C Eq. (5.114)
    return np.linalg.inv(F), bs


def ellipse_axes(theta_deg):
    """1-sigma semi-axes (along x, along y) of the in-plane block, in units of sigma."""
    P, _ = cov2(theta_deg)
    assert abs(P[0, 1]) < 1e-15 * P[0, 0] and abs(P[0, 2]) < 1e-15 * P[0, 0]
    return np.sqrt(P[0, 0]) / SIG5, np.sqrt(P[1, 1]) / SIG5


_a90, _b90 = ellipse_axes(90.0)
assert abs(_a90 - _b90) < 1e-12                                   # a circle at 90 degrees
TH_CLOSE = 20.0
_a20, _b20 = ellipse_axes(TH_CLOSE)
RATIO20 = _a20 / _b20
assert f"{RATIO20:.1f}" == "5.7"
# Monte Carlo: q method with equal weights, true attitude = identity (body = reference)
_P20, BS20 = cov2(TH_CLOSE)
_rng5 = np.random.default_rng(5)
MC5 = []
for _ in range(NMC):
    _bm = [noisy(b, SIG5, _rng5) for b in BS20]
    _A, *_ = q_method(_bm, BS20, [1.0, 1.0])
    MC5.append(dtheta(_A, np.eye(3)))
MC5 = np.array(MC5)
_sx, _sy = MC5[:, 0].std(), MC5[:, 1].std()
RATIO_MC = _sx / _sy
assert f"{RATIO_MC:.1f}" == "5.4" and abs(_sx / np.sqrt(_P20[0, 0]) - 1) < 0.06
assert abs(_sy / np.sqrt(_P20[1, 1]) - 1) < 0.06
IN2 = float(np.mean((MC5[:, 0] / np.sqrt(_P20[0, 0])) ** 2 + (MC5[:, 1] / np.sqrt(_P20[1, 1])) ** 2 < 4))
assert 0.83 < IN2 < 0.89                                          # 2-sigma ellipse holds about 86 percent


# ----------------------------------------------------------------------------
# drawing helpers (as in M04 L1 / M06 L1-L2)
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


def rclamp(m, x0=RBOX[0] + 0.05, x1=CX1 - 0.1):
    """Keep a right-column group inside the content area (shift only)."""
    if m.get_right()[0] > x1:
        m.shift((m.get_right()[0] - x1) * LEFT)
    if m.get_left()[0] < x0:
        m.shift((x0 - m.get_left()[0]) * RIGHT)
    return m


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


def drone_top(c, r=1.25, color=WHITE):
    """Top view of an X quadcopter; the front marker points to +x (scene right)."""
    g = VGroup()
    for a in (45, 135, 225, 315):
        g.add(ok(Line(c, c + r * dirv(a), color=color, stroke_width=6)))
    for a in (45, 135, 225, 315):
        g.add(ok(Circle(radius=0.36 * r / 1.25, color=color, stroke_width=5).move_to(c + r * dirv(a))))
    g.add(ok(Square(side_length=0.5 * r / 1.25, color=color, stroke_width=4, fill_color="#2a3b55", fill_opacity=1)
             .move_to(c)))
    g.add(ok(Triangle(color=SUNC, fill_color=SUNC, fill_opacity=1, stroke_width=4).scale(0.17 * r / 1.25)
             .rotate(-PI / 2).move_to(c + 0.55 * r / 1.25 * RIGHT)))
    return g


# -- a fixed oblique view for 3-D sketches (orthographic) ----------------------
AZ, EL = 35 * D2R, 20 * D2R
V_RIGHT = np.array([-np.sin(AZ), np.cos(AZ), 0.0])
V_UP = np.array([-np.sin(EL) * np.cos(AZ), -np.sin(EL) * np.sin(AZ), np.cos(EL)])


def P3(v, o, s=1.0):
    """Screen point of the 3-D vector v (drawn from the screen origin o, scale s)."""
    v = np.asarray(v, float)
    return np.asarray(o, float) + s * np.array([v @ V_RIGHT, v @ V_UP, 0.0])


def arrow3(o, v, color, s=1.0, sw=SW, tip=0.24, opacity=1.0):
    return arrow2(P3(np.zeros(3), o, s), P3(v, o, s), color, sw, tip, opacity)


def act(e, phi):
    """Active turn of a vector by phi about the unit axis e (the transpose of A_axis)."""
    return A_axis(e, phi).T


def spacecraft(o, C, s=1.0, h=0.45):
    """A box with two solar panels; C maps body components to the drawing frame."""
    corners = np.array([[x, y, z] for x in (-h, h) for y in (-h, h) for z in (-h, h)])
    W = [C @ c for c in corners]
    g = VGroup()
    faces = [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]
    for f in faces:
        g.add(ok(Polygon(*[P3(W[i], o, s) for i in f], color=WHITE, stroke_width=4, fill_color="#2a3b55",
                         fill_opacity=0.55)))
    for sg in (1, -1):
        pan = [C @ np.array([0.0, sg * y, z]) for y, z in ((1.25 * h, -0.8 * h), (3.4 * h, -0.8 * h),
                                                             (3.4 * h, 0.8 * h), (1.25 * h, 0.8 * h))]
        g.add(ok(Polygon(*[P3(p, o, s) for p in pan], color=BODY, stroke_width=4, fill_color="#1d4f6e",
                         fill_opacity=0.9)))
    return g


def ring3(o, axis, v, s=1.0, color=MAGC, n=90, sw=4):
    """The circle traced by the tip of v when it turns about axis (a cone's rim)."""
    pts = [P3(act(axis, a) @ v, o, s) for a in np.linspace(0, 2 * np.pi, n)]
    return ok(DashedVMobject(polyline(pts, color, sw), num_dashes=40))


def triad_frame(v1, v2):
    """The triad of the lesson: t1 = v1, t2 along v1 x v2, t3 = t1 x t2 (columns)."""
    t1 = unit(v1)
    t2 = unit(np.cross(v1, v2))
    return np.column_stack([t1, t2, np.cross(t1, t2)])


def ellipse2(c, a, b, color, sw=6, angle=0.0):
    e = Ellipse(width=2 * a, height=2 * b, color=color, stroke_width=sw).rotate(angle).move_to(c)
    e.audit_ok = True
    return e


class Lecture(LectureScene):
    lecture_id = "m06.L3"
    title = "Static attitude determination"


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
        self.ch_one_arrow()
        self.ch_triad()
        self.ch_wahba()
        self.ch_qmethod()
        self.ch_accuracy()
        self.ch_recap()

    # ==================================================================
    # shared pictures
    # ==================================================================
    O1 = np.array([-3.5, -1.0, 0.0])           # origin of the chapter 1 sketch
    L1 = 3.0                                    # arrow length (scene units)
    SUN_W = unit([0.0, 0.6, 0.8])               # Sun direction in the drawing frame
    MAG_W = unit([0.6, -0.1, 0.8])              # field direction in the drawing frame
    C0 = act([0, 0, 1], 20 * D2R)               # the drawn body at the start

    def craft(self, phi_tracker, axis=None, o=None, s=1.0):
        axis = self.SUN_W if axis is None else axis
        o = self.O1 if o is None else o
        return always_redraw(lambda: spacecraft(o, act(axis, phi_tracker.get_value()) @ self.C0, s))

    def vec_label(self, tex, tip, color, d, fs=MS):
        lab = MathTex(tex, font_size=fs, color=color)
        lab.move_to(np.asarray(tip, float) + np.asarray(d, float))
        return lab

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 6 · about 10 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(card, CX1 - CX0 - 0.6)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.mark_small(card[0])

        o = self.O1
        phi0 = ValueTracker(0.0)
        sc = spacecraft(o, self.C0)
        sun = arrow3(o, self.L1 * self.SUN_W, SUNC)
        mag = arrow3(o, self.L1 * self.MAG_W, MAGC)
        l_sun = Text("Sun", font_size=TX, color=SUNC).next_to(P3(self.L1 * self.SUN_W, o), RIGHT, buff=0.15)
        l_mag = Text("magnetic field", font_size=TX, color=MAGC).next_to(P3(self.L1 * self.MAG_W, o), UP, buff=0.15)
        msg = VGroup(Text("two measured directions", font_size=TX, color=WHITE),
                     Text("→ the full attitude", font_size=TX, color=WHITE)).arrange(DOWN, buff=0.2)
        msg.move_to([3.3, -0.3, 0])
        txt = ("Welcome to Module six, lesson three. A spacecraft measures two directions, the Sun and the Earth's "
               "magnetic field. From these two arrows alone, it can find its full attitude.")
        with self.S(txt, cite="M&C §5.1, p. 184") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, max(0.0, T[1][0] - 0.2))
            self.play(FadeOut(card), FadeIn(sc), run_time=1.0)
            self.play(GrowArrow(sun), FadeIn(l_sun), run_time=1.0)
            self.play(GrowArrow(mag), FadeIn(l_mag), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(msg), run_time=1.0)

        tl = VGroup(
            VGroup(Text("1978", font_size=TX, color=GREY_B), Text("HEAO-B: q method", font_size=TX)),
            VGroup(Text("1979", font_size=TX, color=GREY_B), Text("MAGSAT: needs speed", font_size=TX)),
            VGroup(Text("→", font_size=TX, color=SUNC), Text("QUEST (Shuster)", font_size=TX, color=SUNC)),
        )
        for row in tl:
            row.arrange(RIGHT, buff=0.3)
        tl.arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        self.fitw(tl, RW + 0.4)
        tl.move_to([RX - 0.2, 0.2, 0])
        txt = ("This problem has real history. Davenport's method computed the attitude of an astronomy observatory "
               "satellite. One year later, the Magsat spacecraft needed answers more often than the computers of the "
               "time could give. So a faster algorithm, Quest, was devised for it.")
        with self.S(txt, cite="M&C §5.3.2, p. 189; Ch. 1, p. 2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(tl[0])], keep=[sc, sun, mag, l_sun, l_mag], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(tl[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(tl[2]), run_time=1.0)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module six, lesson three. Lesson two gave you the sensor models. Today you turn their vectors "
               "into an attitude. In lesson four, you build the attitude filter.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[2], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[1], color=GREY_B, scale_factor=1.06), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[3], color=GREY_B, scale_factor=1.06), run_time=1.2)

        # recap of M06 L2 -------------------------------------------------------
        h_back = band_title("From lesson 2")
        th = self.l2_thumbs()
        txt = ("First, a short look back. A gyro adds a wandering bias and white noise to the true rate. Gravity alone "
               "fixes roll and pitch, but not yaw. And a star tracker is weakest about its boresight.")
        with self.S(txt, cite="M&C §4.7.1, p. 143, Eq. (4.31); §5.1, p. 184; §4.2.3, p. 128") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Text("1 · build TRIAD and know", font_size=TX),
            Text("     when it is good enough", font_size=TX),
            Text("2 · solve Wahba's problem", font_size=TX),
            Text("     with Davenport's q method", font_size=TX),
            Text("3 · estimate the attitude accuracy", font_size=TX),
            Text("     from the geometry", font_size=TX),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. You build Triad, and you know when it is good enough. You solve "
               "Wahba's problem with Davenport's q method. And you estimate the attitude accuracy from the geometry.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k, grp in enumerate((goals[0:2], goals[2:4], goals[4:6])):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(grp, shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["One arrow is not enough", "TRIAD", "Wahba's problem", "Davenport's q method",
                        "How good is the answer?", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five short ideas, then a recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l2_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.15)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.45, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.45, 0])
        # 1: gyro output and its wandering bias (illustration)
        c = mid(0)
        rng = np.random.default_rng(3)
        bias = np.cumsum(rng.standard_normal(120)) * 0.09
        bias -= bias.mean()
        outp = bias + 0.25 * rng.standard_normal(120)
        assert np.abs(outp).max() < 1.6
        xs = np.linspace(c[0] - 1.8, c[0] + 1.8, 120)
        g = VGroup(polyline([[x, c[1] + v, 0] for x, v in zip(xs, outp)], BODY, 4, 0.8),
                   polyline([[x, c[1] + v, 0] for x, v in zip(xs, bias)], SUNC, 7))
        out.append(VGroup(g, cap(0, MathTex(r"\tilde\omega = \omega + \beta + \eta_v", font_size=MS))))
        # 2: gravity cannot see a yaw turn
        c = mid(1)
        g = VGroup(drone_top(c, r=0.95),
                   ok(Arc(radius=1.55, start_angle=20 * D2R, angle=70 * D2R, arc_center=c, color=ERR, stroke_width=6)
                      .add_tip(tip_length=0.22)))
        out.append(VGroup(g, cap(1, Text("gravity: not yaw", font_size=TS))))
        # 3: star tracker field of view, roll arc
        c = mid(2)
        h = 1.0
        stars = [(-0.72, 0.55), (0.35, 0.78), (0.8, -0.2), (-0.3, -0.65), (0.15, 0.1), (-0.85, -0.35), (0.6, -0.8)]
        g = VGroup(ok(Square(side_length=2 * h, color=WHITE, stroke_width=5).move_to(c)),
                   *[ok(Star(n=5, outer_radius=0.09, color=WHITE, fill_opacity=1, stroke_width=4)
                        .move_to(c + h * 0.9 * np.array([p[0], p[1], 0]))) for p in stars],
                   ok(Arc(radius=0.6, start_angle=0, angle=1.5 * PI, arc_center=c, color=ERR, stroke_width=6)))
        out.append(VGroup(g, cap(2, Text("roll is the weak axis", font_size=TS))))
        return out

    # ==================================================================
    # 1 · One arrow is not enough
    # ==================================================================
    def ch_one_arrow(self):
        hd = self.heading("1 · One arrow is not enough")
        o, L = self.O1, self.L1
        phi = ValueTracker(0.0)
        sc = self.craft(phi)
        sun_tip = P3(L * self.SUN_W, o)
        sun = arrow3(o, L * self.SUN_W, SUNC)
        l_sun = Tex(r"Sun, $\mathbf b_1$", font_size=MS, color=SUNC)
        l_sun.move_to([-1.0 + l_sun.width / 2, sun_tip[1] + 0.15, 0])     # clear of the cone drawn later
        eq = MathTex(r"\mathbf b_1", r"=", r"A", r"\,\mathbf r_1", font_size=60)
        eq[0].set_color(SUNC)
        eq.move_to([RX + 0.6, 2.0, 0])
        rclamp(eq)
        exp = VGroup(Tex(r"$\mathbf b_1$: measured, in B", font_size=MS, color=SUNC),
                     Tex(r"$\mathbf r_1$: from a model, in N", font_size=MS, color=REF)).arrange(
            DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(exp, RW - 0.6)
        exp.move_to([RX + 0.6, 0.6, 0])
        rclamp(exp)
        txt = ("Your Sun sensor reports a direction in the body frame. Call it b one. A model gives the same direction in "
               "the reference frame. Call it r one. The attitude matrix maps r one onto b one.")
        with self.S(txt, cite="M&C §5.1, pp. 184–185, Eq. (5.1)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(sc), GrowArrow(sun)], rt=1.2)
            self.play(FadeIn(l_sun), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(exp[1]), run_time=1.0)
            self.play(FadeIn(exp[0]), run_time=1.0)
            self.at(t, T[4][0])
            self.play(Write(eq), run_time=1.5)

        q = Text("one direction enough?", font_size=TX, color=SUNC).move_to([RX + 0.6, -1.4, 0])
        with self.S("Before I show it. Is one direction enough to find the attitude?", tone="question") as t:
            self.play(FadeIn(q), run_time=1.0)
        self.wait(PAUSE)

        spin_lab = VGroup(Text("spin about the Sun line:", font_size=TX, color=ERR),
                          Text("the sensor sees no change", font_size=TX, color=ERR)).arrange(DOWN, buff=0.15)
        self.fitw(spin_lab, RW - 0.4)
        spin_lab.move_to([RX + 0.6, -1.4, 0])
        rclamp(spin_lab)
        txt = ("Watch. Spin the spacecraft about the Sun line. The Sun stays at the same place in the body frame, so the "
               "sensor sees no change. One direction leaves this spin free.")
        with self.S(txt, cite="M&C §5.1, p. 184") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeOut(q)], keep=[hd, sc, sun, l_sun, eq, exp], rt=0.6)
            self.play(phi.animate.set_value(2 * PI), run_time=4.0, rate_func=smooth)
            self.at(t, T[2][0])
            self.play(FadeIn(spin_lab), run_time=1.0)

        # the second direction: the magnetometer arrow turns with the body
        phi.set_value(0.0)
        mag_tip = P3(L * self.MAG_W, o)
        field = arrow3(o, L * self.MAG_W, MAGC, sw=13, tip=0.32)
        l_field = Text("field", font_size=TX, color=MAGC).next_to(mag_tip, LEFT, buff=0.25)
        meas = always_redraw(lambda: arrow3(o, L * (act(self.SUN_W, phi.get_value()) @ self.MAG_W), BODY, sw=5, tip=0.2))
        rim = ring3(o, self.SUN_W, L * self.MAG_W, color=BODY)
        l_meas = Text("magnetometer", font_size=TX, color=BODY)
        l_meas.move_to([RX + 0.6, -0.2, 0])
        rclamp(l_meas)
        two = VGroup(Text("only one angle fits", font_size=TX, color=MAGC),
                     Text("two directions fix A", font_size=TX, color=WHITE)).arrange(DOWN, buff=0.2)
        two.move_to([RX + 0.6, -1.5, 0])
        rclamp(two)
        txt = ("Now add the magnetometer. Its arrow is fixed to the body. As the body spins, this arrow sweeps a cone. It "
               "points along the real field at only one angle. Two directions fix the attitude.")
        with self.S(txt, cite="M&C §5.1, p. 184") as t:
            T = self.sent_times(t, txt)
            self.swap([GrowArrow(field), FadeIn(l_field)], keep=[hd, sc, sun, l_sun, eq], rt=1.0)
            self.play(FadeIn(meas), FadeIn(l_meas), run_time=0.8)
            self.at(t, T[2][0])
            self.play(phi.animate.set_value(2 * PI), Create(rim), run_time=3.2, rate_func=linear)
            self.at(t, T[3][0])
            self.play(Indicate(field, color=MAGC, scale_factor=1.1), FadeIn(two[0]), run_time=1.2)
            self.at(t, T[4][0])
            self.play(FadeIn(two[1]), run_time=1.0)

        cnt = VGroup(Tex(r"1 unit vector: 2 numbers", font_size=MS, color=SUNC),
                     Tex(r"attitude: 3 numbers", font_size=MS, color=WHITE),
                     Tex(r"2 unit vectors: 4 numbers", font_size=MS, color=MAGC)).arrange(DOWN, buff=0.45)
        self.fitw(cnt, RW - 0.4)
        cnt.move_to([RX + 0.6, 0.0, 0])
        rclamp(cnt)
        txt = ("Count the numbers. A unit vector carries only two numbers of attitude information, because its length "
               "is fixed. The attitude needs three. So two vectors give four, one more than you need.")
        with self.S(txt, cite="M&C §5.1, p. 184; Ch. 5, pp. 183–184") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(cnt[0])], keep=[hd, sc, sun, l_sun, field, l_field, meas, rim], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(cnt[1]), run_time=0.9)
            self.at(t, T[3][0])
            self.play(FadeIn(cnt[2]), run_time=0.9)

        stat = VGroup(Text("static attitude", font_size=TX, color=SUNC),
                      Text("determination", font_size=TX, color=SUNC),
                      Text("one snapshot", font_size=TX),
                      Text("no dynamics, no memory", font_size=TX),
                      Text("no earlier estimate needed", font_size=TX)).arrange(DOWN, buff=0.35)
        stat[1].next_to(stat[0], DOWN, buff=0.15)
        self.fitw(stat, RW - 0.2)
        stat.move_to([RX + 0.6, 0.0, 0])
        rclamp(stat)
        txt = ("This is static attitude determination. It uses one snapshot, with no dynamics and no memory. And it "
               "needs no earlier estimate of the attitude.")
        with self.S(txt, cite="M&C Ch. 5, p. 183") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(stat[0])], keep=[hd, sc, sun, l_sun, field, l_field, meas, rim], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(stat[1]), FadeIn(stat[2]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(stat[3]), run_time=1.0)

        # quick check: two parallel directions
        par = arrow3(o, 0.7 * L * self.SUN_W, MAGC, sw=9)
        qq = VGroup(Text("both directions parallel:", font_size=TX, color=WHITE),
                    Text("is A fixed?", font_size=TX, color=SUNC)).arrange(DOWN, buff=0.2)
        qq.move_to([RX + 0.6, 0.6, 0])
        rclamp(qq)
        with self.S("Time for a quick check. Your two directions are parallel. Is the attitude fixed?",
                    tone="question") as t:
            self.swap([FadeIn(par), FadeIn(qq)], keep=[hd, sc, sun, l_sun], rt=1.0)
        self.wait(QPAUSE)
        ans = VGroup(Text("no: the spin is free again", font_size=TX, color=ERR),
                     Text("need two directions", font_size=TX, color=WHITE),
                     Text("that are not parallel", font_size=TX, color=WHITE)).arrange(DOWN, buff=0.2)
        self.fitw(ans, RW - 0.4)
        ans.move_to([RX + 0.6, -1.4, 0])
        rclamp(ans)
        phi.set_value(0.0)
        txt = "No. Parallel directions act like one, and leave the spin free. You need two directions that are not parallel."
        with self.S(txt, cite="M&C §5.1, p. 184", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(phi.animate.set_value(2 * PI), FadeIn(ans[0]), run_time=3.0, rate_func=smooth)
            self.at(t, T[1][0])
            self.play(FadeIn(ans[1:]), run_time=1.0)

    # ==================================================================
    # 2 · TRIAD
    # ==================================================================
    def triad_pic(self, o, v1, v2, s=1.0, names=(r"\mathbf v_1", r"\mathbf v_2"), tnames=True, col=WHITE,
                  only_v=False):
        """Two vectors and the triad built from them (t1 lies along v1)."""
        T = triad_frame(v1, v2)
        g = VGroup()
        a1 = arrow3(o, unit(v1), SUNC, s)
        a2 = arrow3(o, unit(v2), MAGC, s)
        l1 = self.vec_label(names[0], P3(unit(v1), o, s), SUNC, 0.45 * unit(P3(unit(v1), o, s) - o + 0.001))
        l2 = self.vec_label(names[1], P3(unit(v2), o, s), MAGC, 0.45 * unit(P3(unit(v2), o, s) - o + 0.001))
        g.add(a1, a2, l1, l2)
        if only_v:
            return g
        a_t2 = arrow3(o, T[:, 1], col, s)
        a_t3 = arrow3(o, T[:, 2], col, s)
        g.add(a_t2, a_t3)
        if tnames:
            for k, a in ((1, a_t2), (2, a_t3)):
                tip = P3(T[:, k], o, s)
                g.add(self.vec_label(rf"\mathbf t_{k + 1}", tip, col, 0.42 * unit(tip - o + 0.001)))
        return g

    def ch_triad(self):
        hd = self.heading("2 · TRIAD")
        o, s = np.array([-3.2, -0.3, 0.0]), 2.3
        V1, V2 = self.SUN_W, self.MAG_W
        base = self.triad_pic(o, V1, V2, s, only_v=True)
        info = VGroup(Text("TRIAD", font_size=40, color=SUNC, weight="BOLD"),
                      Text("Black, 1964", font_size=TX, color=GREY_B),
                      Text("first published method", font_size=TX),
                      Text("exactly two vectors", font_size=TX)).arrange(DOWN, buff=0.3)
        info.move_to([RX + 0.5, 0.6, 0])
        rclamp(info)
        txt = "Triad was the first published method of its kind. It uses exactly two vectors."
        with self.S(txt, cite="M&C Ch. 5, p. 183; §5.1, p. 184") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(base), FadeIn(info[0:2])], rt=1.2)
            self.play(FadeIn(info[2]), run_time=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(info[3]), run_time=0.8)

        full = self.triad_pic(o, V1, V2, s)
        Tm = triad_frame(V1, V2)
        f = VGroup(MathTex(r"\mathbf t_1 = \frac{\mathbf v_1}{\|\mathbf v_1\|}", font_size=MS),
                   MathTex(r"\mathbf t_2 = \frac{\mathbf v_1 \times \mathbf v_2}{\|\mathbf v_1 \times \mathbf v_2\|}",
                           font_size=MS),
                   MathTex(r"\mathbf t_3 = \mathbf t_1 \times \mathbf t_2", font_size=MS)).arrange(
            DOWN, aligned_edge=LEFT, buff=0.35)
        self.fitw(f, RW - 0.2)
        f.move_to([RX + 0.4, 0.3, 0])
        rclamp(f)
        t1lab = self.vec_label(r"\mathbf v_1 = \mathbf t_1", P3(V1, o, s), SUNC, np.array([0.75, 0.3, 0]))
        txt = ("It builds a new frame from the two vectors. The first axis is the first vector. The second axis "
               "lies along their cross product. The third completes a right handed set.")
        with self.S(txt, cite="M&C §5.1, p. 185, Eq. (5.5)") as t:
            T = self.sent_times(t, txt)
            self.swap([], keep=[hd, base], rt=0.6)
            self.at(t, T[1][0])
            self.play(Write(f[0]), ReplacementTransform(base[2], t1lab), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Write(f[1]), GrowArrow(full[4]), FadeIn(full[6]), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Write(f[2]), GrowArrow(full[5]), FadeIn(full[7]), run_time=1.5)

        # once in N, once in B
        oL, oR, s2 = np.array([-3.9, -0.6, 0.0]), np.array([2.9, -0.6, 0.0]), 1.75
        A_draw = A_axis([0.2, 0.3, 1.0], 75 * D2R)      # a drawing attitude chosen so both triads read well
        refp = self.triad_pic(oL, V1, V2, s2, names=(r"\mathbf r_1", r"\mathbf r_2"), col=REF, tnames=False)
        bodp = self.triad_pic(oR, A_draw @ V1, A_draw @ V2, s2, names=(r"\mathbf b_1", r"\mathbf b_2"), col=BODY,
                              tnames=False)
        capL = Text("reference triad, in N", font_size=TS, color=REF).move_to([oL[0], -2.75, 0])
        capR = Text("body triad, in B", font_size=TS, color=BODY).move_to([oR[0], -2.75, 0])
        bend = ok(CurvedArrow(np.array([-1.6, 1.9, 0]), np.array([0.8, 1.9, 0]), angle=-0.6, color=WHITE,
                              stroke_width=6))
        mapf = MathTex(r"A\,\mathbf t_i^{(r)} = \mathbf t_i^{(b)}", font_size=MS).move_to([-0.4, 2.45, 0])
        txt = ("Do this twice, once with the body vectors, and once with the reference vectors. The attitude must turn "
               "each reference axis onto its body partner. How to write A from the two triads is your first exercise.")
        with self.S(txt, cite="M&C §5.1, p. 185, Eqs. (5.3)–(5.4)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(refp), FadeIn(capL)], keep=[hd], rt=1.0)
            self.play(FadeIn(bodp), FadeIn(capR), run_time=1.0)
            self.at(t, T[1][0])
            self.play(Create(bend), Write(mapf), run_time=1.5)

        # what happens to an error in the second vector
        delta = ValueTracker(0.0)

        def v2now():
            return act(V1, delta.get_value()) @ V2
        ghost = VGroup(arrow3(o, Tm[:, 1], GREY_D, s, sw=5), arrow3(o, Tm[:, 2], GREY_D, s, sw=5))
        live = always_redraw(lambda: VGroup(
            arrow3(o, v2now(), MAGC, s),
            arrow3(o, triad_frame(V1, v2now())[:, 1], WHITE, s),
            arrow3(o, triad_frame(V1, v2now())[:, 2], WHITE, s)))
        a_v1 = arrow3(o, V1, SUNC, s)
        l_v1 = self.vec_label(r"\mathbf t_1 = \mathbf b_1", P3(V1, o, s), SUNC, np.array([0.95, 0.25, 0]))
        q = VGroup(Text("the field has an error", font_size=TX),
                   Text("where does it go?", font_size=TX, color=SUNC)).arrange(DOWN, buff=0.2)
        self.fitw(q, RW - 0.2)
        q.move_to([RX + 0.5, 1.6, 0])
        rclamp(q)
        txt = "Before I show it. The field reading has an error. Where does that error go?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(a_v1), FadeIn(l_v1), FadeIn(live), FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(PAUSE)
        res = VGroup(MathTex(r"A\,\mathbf r_1 = \mathbf b_1\ \ \text{exactly}", font_size=MS, color=SUNC),
                     Text("a turn about b₁", font_size=TX, color=WHITE),
                     Text("(error exaggerated)", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.3)
        self.fitw(res, RW - 0.2)
        res.move_to([RX + 0.5, -0.9, 0])
        rclamp(res)
        txt = ("The first axis is the Sun vector, exactly. So the field error can only turn the triad about the Sun "
               "line. Triad trusts its first vector completely.")
        with self.S(txt, cite="M&C §5.1, p. 185") as t:
            T = self.sent_times(t, txt)
            self.add(ghost)
            self.play(FadeIn(res[0]), run_time=1.0)
            self.at(t, T[1][0])
            self.play(delta.animate.set_value(35 * D2R), FadeIn(res[1:]), run_time=2.0)
            self.play(Indicate(a_v1, color=SUNC, scale_factor=1.1), run_time=1.0)

        # the order matters: two thousand snapshots
        y1, y2, x0, k = 0.4, -0.9, -3.2, 3.6
        b_sf = ok(Rectangle(width=k * RMS_SF, height=0.6, stroke_width=0, fill_color=SUNC, fill_opacity=1))
        b_mf = ok(Rectangle(width=k * RMS_MF, height=0.6, stroke_width=0, fill_color=MAGC, fill_opacity=1))
        b_sf.move_to([x0 + k * RMS_SF / 2, y1, 0])
        b_mf.move_to([x0 + k * RMS_MF / 2, y2, 0])
        lab_sf = Text("Sun first", font_size=TX, color=SUNC).next_to([x0, y1, 0], LEFT, buff=0.25)
        lab_mf = Text("field first", font_size=TX, color=MAGC).next_to([x0, y2, 0], LEFT, buff=0.25)
        v_sf = Text(f"{RMS_SF:.1f}°", font_size=TX).next_to(b_sf, RIGHT, buff=0.2)
        v_mf = Text(f"{RMS_MF:.1f}°", font_size=TX).next_to(b_mf, RIGHT, buff=0.2)
        top = VGroup(Text("2000 simulated snapshots · RMS attitude error", font_size=TS, color=GREY_B),
                     Text("Sun sensor 0.1° · magnetometer 1°", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.15)
        self.fitw(top, CX1 - CX0 - 0.6)
        top.move_to([0, 2.1, 0])
        rule = Text("put the more accurate sensor first", font_size=TX, color=SUNC).move_to([0, -2.4, 0])
        txt = ("Let's test the order with many simulated snapshots. The Sun sensor has an error of zero point "
               "one degrees, the magnetometer one degree. With the Sun first, the typical error is one point zero "
               "degrees. With the field first, it is one point five.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(top)], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(GrowFromEdge(b_sf, LEFT), FadeIn(lab_sf), run_time=1.0)
            self.play(FadeIn(v_sf), run_time=0.6)
            self.at(t, T[3][0])
            self.play(GrowFromEdge(b_mf, LEFT), FadeIn(lab_mf), run_time=1.0)
            self.play(FadeIn(v_mf), run_time=0.6)
        with self.S("So put the more accurate sensor first.", cite="M&C §5.1, p. 185", tone="key") as t:
            self.play(FadeIn(rule), run_time=1.0)

        # quick check: ten stars
        c = np.array([-2.6, -0.2, 0.0])
        h = 2.3
        STAR10 = [(-0.75, 0.6), (-0.2, 0.82), (0.45, 0.7), (0.82, 0.15), (0.55, -0.4), (0.0, -0.1), (-0.5, -0.25),
                  (-0.85, -0.7), (0.2, -0.78), (0.78, -0.82)]
        fov = ok(Square(side_length=2 * h, color=WHITE, stroke_width=5).move_to(c))
        stars = VGroup(*[ok(Star(n=5, outer_radius=0.14, color=WHITE, fill_opacity=1, stroke_width=4)
                            .move_to(c + h * 0.9 * np.array([p[0], p[1], 0]))) for p in STAR10])
        qq = VGroup(Text("a star tracker sees 10 stars", font_size=TX),
                    Text("how many can TRIAD use?", font_size=TX, color=SUNC)).arrange(DOWN, buff=0.2)
        self.fitw(qq, RW - 0.2)
        qq.move_to([RX + 0.5, 1.4, 0])
        rclamp(qq)
        with self.S("Time for a quick check. A star tracker sees ten stars. How many can Triad use?",
                    tone="question") as t:
            self.swap([FadeIn(fov), FadeIn(stars), FadeIn(qq)], keep=[hd], rt=1.0)
        self.wait(QPAUSE)
        ans = VGroup(Text("two, with no weights", font_size=TX, color=SUNC),
                     Text("trusts the first completely", font_size=TX),
                     Text("best sensor first", font_size=TX)).arrange(DOWN, buff=0.25)
        self.fitw(ans, RW - 0.2)
        ans.move_to([RX + 0.5, -1.1, 0])
        rclamp(ans)
        rings = VGroup(*[ok(Circle(radius=0.3, color=SUNC, stroke_width=6).move_to(stars[i])) for i in (1, 4)])
        txt = ("Only two. Triad uses exactly two vectors, and gives them no weights. It trusts the first one "
               "completely, so put your best sensor first.")
        with self.S(txt, cite="M&C §5.1, pp. 184–185; §5.2, p. 186", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Create(rings), FadeIn(ans[0]), *[st.animate.set_opacity(0.35) for i, st in enumerate(stars)
                                                     if i not in (1, 4)], run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(ans[1:]), run_time=1.0)

    # ==================================================================
    # 3 · Wahba's problem
    # ==================================================================
    def ch_wahba(self):
        hd = self.heading("3 · Wahba's problem")
        c, R = np.array([-3.4, -0.2, 0.0]), 2.1
        phi = ValueTracker(0.0)
        circ = ok(Circle(radius=R, color=GREY_D, stroke_width=4).move_to(c))
        meas = VGroup(*[arrow2(c, c + R * dirv(a), BODY) for a in MEAS_ANG])

        def cand():
            return VGroup(*[arrow2(c, c + R * dirv(a + phi.get_value()), REF, sw=6) for a in REF_ANG])

        def gaps():
            return VGroup(*[ok(Line(c + R * dirv(a + phi.get_value()), c + R * dirv(m), color=ERR, stroke_width=8))
                            for a, m in zip(REF_ANG, MEAS_ANG)])
        cand_m = always_redraw(cand)
        gaps_m = always_redraw(gaps)
        leg = VGroup(VGroup(ok(Line(ORIGIN, 0.6 * RIGHT, color=BODY, stroke_width=8)),
                            MathTex(r"\mathbf b_i\ \text{measured}", font_size=MS, color=BODY)).arrange(RIGHT, buff=0.2),
                     VGroup(ok(Line(ORIGIN, 0.6 * RIGHT, color=REF, stroke_width=8)),
                            MathTex(r"A\,\mathbf r_i\ \text{candidate}", font_size=MS, color=REF)).arrange(RIGHT, buff=0.2),
                     VGroup(ok(Line(ORIGIN, 0.6 * RIGHT, color=ERR, stroke_width=8)),
                            Text("misfit", font_size=TX, color=ERR)).arrange(RIGHT, buff=0.2)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        self.fitw(leg, RW - 0.4)
        leg.move_to([RX + 0.3, 1.55, 0])
        rclamp(leg)
        sk = Text("sketch: turns in a plane", font_size=TS, color=GREY_B).move_to([c[0], -2.85, 0])
        txt = ("Now you have many vectors, and some are better than others. Picture it in a plane. Blue arrows are the "
               "measurements. Grey arrows are the reference vectors, turned by a candidate attitude. The red gaps are "
               "the misfits.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(circ), FadeIn(sk)], rt=1.0)
            self.at(t, T[2][0])
            self.play(LaggedStart(*[GrowArrow(a) for a in meas], lag_ratio=0.3), FadeIn(leg[0]), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(cand_m), FadeIn(leg[1]), run_time=1.2)
            self.at(t, T[4][0])
            self.play(FadeIn(gaps_m), FadeIn(leg[2]), run_time=1.0)

        # the loss as the candidate turns
        px0, py0, kx, ky = 0.9, -2.5, 5.0 / 80.0, 3.0 / LOSS.max()
        axes = VGroup(ok(arrow2([px0, py0, 0], [px0 + 5.5, py0, 0], NC, 5, 0.2)),
                      ok(arrow2([px0, py0, 0], [px0, py0 + 3.4, 0], NC, 5, 0.2)))
        xl = MathTex(r"\text{turn}", font_size=MS, color=NC).move_to([px0 + 5.0, py0 - 0.4, 0])
        yl = MathTex(r"L", font_size=MS, color=NC).move_to([px0 - 0.35, py0 + 3.1, 0])

        def curve_to(p):
            pts = [[px0 + kx * x, py0 + ky * y, 0] for x, y in zip(PHIS, LOSS) if x <= p + 1e-9]
            if len(pts) < 2:
                pts = [pts[0], pts[0]]
            return polyline(pts, WHITE, 6)
        crv = always_redraw(lambda: curve_to(phi.get_value()))
        dot = always_redraw(lambda: ok(Dot([px0 + kx * phi.get_value(), py0 + ky * loss2(phi.get_value()), 0],
                                           radius=0.11, color=SUNC)))
        best = Text("best fit", font_size=TX, color=SUNC).move_to([px0 + kx * PHI_BEST, py0 + 0.9, 0])
        txt = ("Turn the candidate, and add up the squared gaps. The total falls to a minimum, then rises again. The "
               "best attitude sits at the bottom.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(axes), FadeIn(xl), FadeIn(yl), FadeIn(crv), FadeIn(dot)],
                      keep=[hd, circ, meas, cand_m, gaps_m, sk], rt=1.0)
            self.play(phi.animate.set_value(80.0), run_time=4.0, rate_func=linear)
            full = curve_to(80.0)
            self.remove(crv)
            self.add(full)
            self.at(t, T[2][0])
            self.play(phi.animate.set_value(PHI_BEST), FadeIn(best), run_time=1.6)

        f = VGroup(MathTex(r"L(A) = \tfrac12 \sum_i w_i\, \|\mathbf b_i - A\,\mathbf r_i\|^2", font_size=MS),
                   MathTex(r"A^TA = I,\quad \det A = +1", font_size=MS, color=GREY_B)).arrange(DOWN, buff=0.4)
        self.fitw(f, RW - 0.2)
        f.move_to([RX + 0.3, 0.9, 0])
        rclamp(f)
        who = Text("Grace Wahba, 1965", font_size=TX, color=SUNC).move_to([RX + 0.3, -1.0, 0])
        txt = ("This is Wahba's problem, posed one year after Triad. Find the rotation that minimizes the weighted "
               "squared misfits. And A must stay a rotation, with its transpose as its inverse and a determinant of "
               "plus one.")
        with self.S(txt, cite="M&C Ch. 5, p. 183; §5.2, p. 186, Eq. (5.7)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(who)], keep=[hd, circ, meas, cand_m, gaps_m, sk], rt=1.0)
            self.at(t, T[1][0])
            self.play(Write(f[0]), run_time=1.8)
            self.at(t, T[2][0])
            self.play(FadeIn(f[1]), run_time=1.0)

        # weights
        qw = VGroup(MathTex(r"\sigma_2 = 3\,\sigma_1", font_size=MS, color=MAGC),
                    Text("how much less weight?", font_size=TX, color=SUNC)).arrange(DOWN, buff=0.3)
        qw.move_to([RX + 0.3, -1.4, 0])
        rclamp(qw)
        with self.S("Before I show it. One sensor has three times the noise. How much less weight should it get?",
                    tone="question") as t:
            self.swap([FadeIn(qw)], keep=[hd, circ, meas, cand_m, gaps_m, sk, f], rt=1.0)
        self.wait(PAUSE)
        wf = MathTex(r"w_i = \frac{1}{\sigma_i^2}", font_size=60, color=SUNC).move_to([RX - 1.5, -1.3, 0])
        wr = MathTex(rf"w_1 : w_2 = {W_RATIO:.0f} : 1", font_size=MS).move_to([RX + 1.5, -1.3, 0])
        txt = ("Nine times less. The weight is one over the noise variance. With these weights, the answer is also "
               "the best estimate.")
        with self.S(txt, cite="M&C §5.5.2, pp. 206–207, Eq. (5.112)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(wr)], keep=[hd, circ, meas, cand_m, gaps_m, sk, f], rt=1.0)
            self.at(t, T[1][0])
            self.play(Write(wf), run_time=1.2)

        g = VGroup(MathTex(r"\min L \iff \max\ \operatorname{tr}(A\,B^T)", font_size=MS),
                   MathTex(r"B = \sum_i w_i\,\mathbf b_i\,\mathbf r_i^T", font_size=MS, color=SUNC),
                   Text("attitude profile matrix · 3×3", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.4)
        self.fitw(g, CX1 - CX0 - 0.6)
        g.move_to([0, 0.2, 0])
        txt = ("For unit vectors, expand the square. Then minimizing the loss is the same as maximizing one number, the "
               "trace of A times B transpose. B is the attitude profile matrix. It packs every vector and weight into "
               "one three by three matrix.")
        with self.S(txt, cite="M&C §5.2, p. 186, Eqs. (5.8)–(5.11)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(g[0])], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(Write(g[1]), run_time=1.4)
            self.at(t, T[3][0])
            self.play(FadeIn(g[2]), run_time=0.9)
        with self.S("Wahba's problem asks for the rotation that best fits all the weighted vectors.",
                    cite="M&C §5.2, p. 186", tone="key") as t:
            self.play(Indicate(g[0], color=SUNC, scale_factor=1.08), run_time=1.5)

    # ==================================================================
    # 4 · Davenport's q method
    # ==================================================================
    def eig_bars(self, lam, x0, y0, w=0.75, gap=0.35, k=1.6, top=SUNC, tie=False):
        g = VGroup()
        base = ok(Line([x0 - 0.2, y0, 0], [x0 + 4 * w + 3 * gap + 0.2, y0, 0], color=NC, stroke_width=4))
        g.add(base)
        for i, l in enumerate(lam):
            hgt = max(abs(l) * k, 0.02)
            col = top if (i == 3 or (tie and i == 2)) else GREY_B
            r = ok(Rectangle(width=w, height=hgt, stroke_width=0, fill_color=col, fill_opacity=1))
            r.move_to([x0 + w / 2 + i * (w + gap), y0 + np.sign(l) * hgt / 2, 0])
            g.add(r)
        return g

    def ch_qmethod(self):
        hd = self.heading("4 · Davenport's q method")
        f1 = MathTex(r"\operatorname{tr}\big(A(q)\,B^T\big)", r"=", r"q^T K\, q", font_size=60)
        f1[2].set_color(SUNC)
        f1.move_to([0, 1.6, 0])
        quad = Text("A(q) is quadratic in q", font_size=TX, color=GREY_B).move_to([0, 0.4, 0])
        txt = ("How do you find that best rotation? Davenport wrote A in terms of the quaternion. A of q is quadratic "
               "in q, so the gain becomes a quadratic form, q transpose K q.")
        with self.S(txt, cite="M&C §2.9.3, p. 46; §5.3.1, p. 187, Eqs. (5.16)–(5.17)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd)], rt=0.8)
            self.at(t, T[1][0])
            self.play(Write(f1[0]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(quad), Write(f1[1:]), run_time=1.4)

        Km = MathTex(r"K = \begin{bmatrix} B + B^T - \operatorname{tr}(B)\, I_3 & \mathbf z \\ "
                     r"\mathbf z^T & \operatorname{tr}(B) \end{bmatrix}", font_size=MS)
        Km.move_to([0, -0.9, 0])
        zc = VGroup(Tex(r"$\mathbf z$: from $B - B^T$", font_size=MS, color=SUNC),
                    Text("its exact signs: your exercise", font_size=TX, color=SUNC)).arrange(DOWN, buff=0.15)
        zc.move_to([0, -2.5, 0])
        txt = ("K is a symmetric four by four matrix, built only from B. Its vector z comes from the antisymmetric part "
               "of B. The exact signs depend on the convention, and finding them is your exercise.")
        with self.S(txt, cite="M&C §5.3.1, pp. 187–188, Eqs. (5.17)–(5.18)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeOut(quad), Write(Km)], keep=[hd, f1], rt=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(zc[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(zc[1]), run_time=1.0)

        # a 2-D sketch: a quadratic form on the unit circle
        c = np.array([-3.4, -0.35, 0.0])
        kr = 2.35 / max(_f2)
        circ = ok(Circle(radius=1.0, color=GREY_D, stroke_width=4).move_to(c))
        phi = ValueTracker(0.0)

        def fval(p):
            x = np.array([np.cos(p), np.sin(p)])
            return float(x @ K2 @ x)
        xv = always_redraw(lambda: arrow2(c, c + dirv(np.degrees(phi.get_value())), BODY, sw=7, tip=0.2))
        ray = always_redraw(lambda: arrow2(c, c + kr * fval(phi.get_value()) * dirv(np.degrees(phi.get_value())),
                                           SUNC, sw=5, tip=0.2, opacity=0.9))

        def trace_to(p):
            ps = np.linspace(0, max(p, 1e-3), max(2, int(120 * p / (2 * PI)) + 2))
            return polyline([c + kr * fval(a) * dirv(np.degrees(a)) for a in ps], SUNC, 6)
        trc = always_redraw(lambda: trace_to(phi.get_value()))
        sk = VGroup(Text("2-D sketch", font_size=TS, color=GREY_B),
                    MathTex(r"\max_{\|\mathbf x\| = 1}\ \mathbf x^T K_2\, \mathbf x", font_size=MS)).arrange(DOWN, buff=0.3)
        sk.move_to([RX + 0.3, 1.7, 0])
        rclamp(sk)
        with self.S("Before I show it. Which unit q makes q transpose K q largest?", tone="question") as t:
            self.swap([FadeIn(circ), FadeIn(xv), FadeIn(sk)], keep=[hd], rt=1.0)
        self.wait(PAUSE)
        e_ang = EIG2_ANG
        eline = dashed(c - 2.7 * dirv(e_ang), c + 2.7 * dirv(e_ang), WHITE, 5)
        elab = Text("top eigenvector", font_size=TX, color=WHITE).move_to([RX + 0.3, -0.1, 0])
        larrow = ok(arrow2([RX - 1.4, -0.1, 0], c + 2.75 * dirv(e_ang) + np.array([0.15, 0.0, 0]), WHITE, 5, 0.2))
        txt = ("In two dimensions you can see it. Sweep a unit vector around the circle, and draw the value of the "
               "quadratic form. It peaks along one special direction, the eigenvector with the largest eigenvalue.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.add(trc, ray)
            self.at(t, T[1][0])
            self.play(phi.animate.set_value(2 * PI), run_time=5.0, rate_func=linear)
            self.at(t, T[2][0])
            self.play(Create(eline), FadeIn(elab), GrowArrow(larrow), run_time=1.4)
            self.play(phi.animate.set_value(2 * PI + e_ang * D2R), run_time=1.2)

        res = VGroup(Tex(r"4-D: $\hat q$ = eigenvector of $K$", font_size=MS, color=SUNC),
                     Tex(r"for its largest eigenvalue", font_size=MS, color=SUNC)).arrange(DOWN, buff=0.2)
        self.fitw(res, RW - 0.2)
        res.move_to([RX + 0.3, -1.9, 0])
        rclamp(res)
        txt = ("The same holds in four dimensions. The optimal quaternion is the eigenvector of K for its largest "
               "eigenvalue.")
        with self.S(txt, cite="M&C §5.3.1, p. 188, Eq. (5.23)") as t:
            self.play(FadeIn(res), run_time=1.2)

        # one snapshot with three vectors
        x0, y0 = -5.6, -0.1
        bars = self.eig_bars(LAM4, x0, y0)
        lam_l = MathTex(r"\lambda_{\max}", font_size=MS, color=SUNC).next_to(bars[4], UP, buff=0.15)
        bcap = Text("eigenvalues of K", font_size=TS, color=GREY_B).move_to([x0 + 2.0, -2.45, 0])
        sig = Text("Sun 0.1° · field 1° · star 0.2°", font_size=TS, color=GREY_B).move_to([0, 2.35, 0])
        qh = VGroup(MathTex(r"\hat q", font_size=MS, color=SUNC), col_vector(Q4S)).arrange(DOWN, buff=0.2)
        qt = VGroup(MathTex(r"q_{\text{true}}", font_size=MS, color=GREY_B), col_vector(QTS)).arrange(DOWN, buff=0.2)
        cols = VGroup(qh, qt).arrange(RIGHT, buff=0.8).move_to([2.6, 0.0, 0])
        err = Text(f"attitude error {ERR4:.1f}°", font_size=TX, color=SUNC).move_to([2.6, -2.45, 0])
        txt = ("Let's run it on one snapshot with three vectors, the Sun, the field and one star. Numpy's eigenvalue solver returns "
               "four eigenvalues. Take the eigenvector of the largest. Its attitude is just zero point one degrees "
               "from the truth.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(sig)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(bars), FadeIn(bcap), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(lam_l), FadeIn(qh), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(qt), FadeIn(err), run_time=1.2)

        # quick check: parallel vectors
        x1 = -1.9
        barp = self.eig_bars(LAM_PAR, x1, -1.0, k=0.95, tie=True)
        qq = VGroup(Text("two parallel vectors:", font_size=TX),
                    Text("what happens to the top eigenvalues?", font_size=TX, color=SUNC)).arrange(DOWN, buff=0.2)
        self.fitw(qq, CX1 - CX0 - 0.6)
        qq.move_to([0, 2.1, 0])
        bcp = Text("eigenvalues of K", font_size=TS, color=GREY_B).move_to([x1 + 2.0, -2.45, 0])
        with self.S("Time for a quick check. The two vectors are parallel. What happens to the top eigenvalues?",
                    tone="question") as t:
            self.swap([FadeIn(qq)], keep=[hd], rt=1.0)
        self.wait(QPAUSE)
        tie = Text("a tie: the data do not fix the attitude", font_size=TX, color=ERR)
        self.fitw(tie, CX1 - CX0 - 0.6)
        tie.move_to([0, 0.75, 0])
        txt = "They tie. Then the answer is not unique, because the data cannot fix the attitude."
        with self.S(txt, cite="M&C §5.3.1, p. 189") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(barp), FadeIn(bcp), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(tie), run_time=1.0)

        hist = VGroup(
            VGroup(Text("1979 · MAGSAT", font_size=TX, color=GREY_B),
                   Text("4×4 eigenproblem: too slow", font_size=TX)).arrange(DOWN, buff=0.15),
            VGroup(Text("QUEST (Shuster)", font_size=TX, color=SUNC),
                   Text("Newton–Raphson on the", font_size=TX),
                   Text("characteristic equation of K", font_size=TX)).arrange(DOWN, buff=0.15),
            VGroup(Text("today: robust eigen solvers", font_size=TX, color=GREY_B),
                   Text("numpy.linalg.eigh is fine", font_size=TX, color=BODY)).arrange(DOWN, buff=0.15),
        ).arrange(DOWN, buff=0.5)
        self.fitw(hist, CX1 - CX0 - 0.6)
        hist.move_to([0, -0.15, 0])
        txt = ("On early computers, the q method could not run often enough for Magsat. So Quest "
               "finds the largest eigenvalue by Newton Raphson iteration on the characteristic equation. Today, the "
               "book still calls Davenport's method the best choice, when a robust eigenvalue solver is available.")
        with self.S(txt, cite="M&C §5.3.2, pp. 189–191; §5.3.1, p. 189; Ch. 1, p. 2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hist[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(hist[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(hist[2]), run_time=1.0)
        key = MathTex(r"\hat q = \text{eigenvector of } K \text{ for } \lambda_{\max}", font_size=MS, color=SUNC)
        self.fitw(key, CX1 - CX0 - 0.6)
        key.move_to([0, 0.0, 0])
        with self.S("The best quaternion is the eigenvector of K with the largest eigenvalue.",
                    cite="M&C §5.3.1, p. 188, Eq. (5.23)", tone="key") as t:
            self.swap([FadeIn(key)], keep=[hd], rt=1.0)

    # ==================================================================
    # 5 · How good is the answer?
    # ==================================================================
    def disk3(self, o, b, s, r=1.1, color=BODY):
        b = unit(b)
        u = unit(np.cross(b, [0.3, 0.2, 1.0]))
        v = np.cross(b, u)
        pts = [P3(r * (np.cos(a) * u + np.sin(a) * v), o, s) for a in np.linspace(0, 2 * np.pi, 80)]
        d = Polygon(*pts, color=color, stroke_width=4, fill_color=color, fill_opacity=0.25)
        d.audit_ok = True
        return d

    def ch_accuracy(self):
        hd = self.heading("5 · How good is the answer?")
        o, s = np.array([-3.4, -0.6, 0.0]), 1.0
        bdir = unit([0.1, 0.55, 0.85])
        phi = ValueTracker(0.0)
        sc = self.craft(phi, axis=bdir, o=o)
        disk = self.disk3(o, bdir, s, r=1.6)
        ab = arrow3(o, 2.5 * bdir, BODY)
        lb = self.vec_label(r"\mathbf b", P3(2.5 * bdir, o, s), BODY, np.array([0.35, 0.1, 0]))
        info = VGroup(Text("no information about", font_size=TX, color=ERR),
                      Text("a turn about b itself", font_size=TX, color=ERR),
                      Text("information: the plane ⟂ b", font_size=TX, color=BODY),
                      MathTex(r"I - \mathbf b\,\mathbf b^T", font_size=MS, color=BODY)).arrange(DOWN, buff=0.22)
        info[2].shift(0.25 * DOWN)
        info[3].shift(0.25 * DOWN)
        self.fitw(info, RW - 0.2)
        info.move_to([RX + 0.4, 0.2, 0])
        rclamp(info)
        txt = ("How good is the answer? Start with one vector. It tells you nothing about a rotation about itself. Its "
               "information lies only in the plane perpendicular to it.")
        with self.S(txt, cite="M&C §5.5.2, pp. 206–207, Eq. (5.114)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(sc), GrowArrow(ab), FadeIn(lb)], rt=1.0)
            self.at(t, T[2][0])
            self.play(phi.animate.set_value(2 * PI), FadeIn(info[0:2]), run_time=3.0, rate_func=smooth)
            self.at(t, T[3][0])
            self.play(FadeIn(disk), FadeIn(info[2:]), run_time=1.2)

        Pf = MathTex(r"P_{\theta\theta} = \Big[\sum_i \sigma_i^{-2}", r"\big(I - \mathbf b_i\mathbf b_i^T\big)",
                     r"\Big]^{-1}", font_size=MS)
        Pf[1].set_color(BODY)
        self.fitw(Pf, CX1 - CX0 - 0.8)
        Pf.move_to([0, 1.2, 0])
        br = ok(Brace(Pf[1], DOWN, color=BODY))
        brl = Text("information of one vector", font_size=TX, color=BODY).next_to(br, DOWN, buff=0.15)
        notes = VGroup(Text("attitude error covariance, body frame", font_size=TX, color=WHITE),
                       Text("small noise, symmetric about each b", font_size=TS, color=GREY_B)
                       ).arrange(DOWN, buff=0.3)
        self.fitw(notes, CX1 - CX0 - 0.6)
        notes.move_to([0, -1.9, 0])
        txt = ("Add up the information of all the vectors, each weighted by one over its noise variance. The inverse of "
               "the sum is the covariance of the attitude error, in the body frame. This assumes small noise that is "
               "symmetric about each vector.")
        with self.S(txt, cite="M&C §5.5.2, pp. 205–206, Eqs. (5.107), (5.112)–(5.114)") as t:
            T = self.sent_times(t, txt)
            self.swap([Write(Pf)], keep=[hd], rt=1.5)
            self.play(GrowFromCenter(br), FadeIn(brl), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(notes[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(notes[1]), run_time=1.0)

        # two vectors in a plane: the error ellipse for turns about axes in that plane
        c = np.array([-0.2, -0.35, 0.0])
        th = ValueTracker(90.0)
        kE, La = 1.25, 2.2

        def vecs():
            h = th.get_value() / 2
            return VGroup(arrow2(c, c + La * dirv(h), SUNC), arrow2(c, c + La * dirv(-h), MAGC))

        def ell():
            a, b = ellipse_axes(th.get_value())
            return ellipse2(c, kE * a, kE * b, ERR, 6)
        vv = always_redraw(vecs)
        ee = always_redraw(ell)
        lbl = always_redraw(lambda: VGroup(
            self.vec_label(r"\mathbf b_1", c + La * dirv(th.get_value() / 2), SUNC, 0.4 * dirv(th.get_value() / 2)),
            self.vec_label(r"\mathbf b_2", c + La * dirv(-th.get_value() / 2), MAGC, 0.4 * dirv(-th.get_value() / 2))))
        cap = VGroup(Text("error of turns about axes in this plane", font_size=TS, color=ERR),
                     Text("equal noise on both vectors", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.12)
        self.fitw(cap, CX1 - CX0 - 0.6)
        cap.move_to([0, 2.3, 0])
        txt = ("Let's draw it for two vectors with equal noise. Look at the error of turns about axes in their plane. "
               "With the vectors ninety degrees apart, it is a circle.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(vv), FadeIn(lbl), FadeIn(cap)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(ee), run_time=1.2)
        qc = Text("closer together: which error grows?", font_size=TX, color=SUNC).move_to([0, -2.75, 0])
        with self.S("Before I show it. The two directions move closer. Which error grows?", tone="question") as t:
            self.play(FadeIn(qc), run_time=1.0)
        self.wait(PAUSE)
        rat = Text(f"20° apart: {RATIO20:.1f} × longer along the common direction", font_size=TX, color=ERR)
        self.fitw(rat, CX1 - CX0 - 0.6)
        rat.move_to([0, -2.75, 0])
        txt = ("The error about their common direction grows. At twenty degrees apart, it is five point seven times "
               "larger than across.")
        with self.S(txt, cite="M&C §5.5.3, pp. 207–208, Eq. (5.120)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(qc), th.animate.set_value(TH_CLOSE), run_time=3.0, rate_func=smooth)
            self.at(t, T[1][0])
            self.play(FadeIn(rat), run_time=1.0)

        # check by simulation
        cs = np.array([0.0, -0.3, 0.0])
        sx = 1.55 / np.sqrt(_P20[0, 0])                     # 1 sigma along x -> 1.55 units
        pts = MC5[:700, :2] * sx
        keep = (np.abs(pts[:, 0]) < 6.3) & (np.abs(pts[:, 1]) < 2.2)
        assert keep.mean() > 0.97
        dots = VGroup(*[ok(Dot(cs + np.array([p[0], p[1], 0]), radius=0.04, color=WHITE, fill_opacity=0.75))
                        for p in pts[keep]])
        e2 = ellipse2(cs, 2 * sx * np.sqrt(_P20[0, 0]), 2 * sx * np.sqrt(_P20[1, 1]), ERR, 6)
        txtm = VGroup(Text(f"predicted {RATIO20:.1f} · simulated {RATIO_MC:.1f}", font_size=TX, color=WHITE),
                      Text(f"2σ ellipse holds {100 * IN2:.0f} % of 2000 snapshots", font_size=TS, color=ERR)
                      ).arrange(DOWN, buff=0.2)
        self.fitw(txtm, CX1 - CX0 - 0.6)
        txtm.move_to([0, 2.2, 0])
        txt = ("Let's check it. We simulate many snapshots and solve each with the q method. The ratio comes out at "
               "five point four, close to the prediction.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(e2)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[FadeIn(d_) for d_ in dots], lag_ratio=0.002), run_time=2.0)
            self.at(t, T[2][0])
            self.play(FadeIn(txtm), run_time=1.0)

        # quick check: one vector along b3
        o3 = np.array([-3.0, -1.1, 0.0])
        ax3 = VGroup(arrow3(o3, 2.0 * np.array([1.0, 0, 0]), GREY_B, sw=5),
                     arrow3(o3, 2.0 * np.array([0, 1.0, 0]), GREY_B, sw=5),
                     arrow3(o3, 2.6 * np.array([0, 0, 1.0]), BODY, sw=8))
        l3 = VGroup(self.vec_label(r"\mathbf b_1", P3([2.0, 0, 0], o3), GREY_B, np.array([-0.3, -0.3, 0])),
                    self.vec_label(r"\mathbf b_2", P3([0, 2.0, 0], o3), GREY_B, np.array([0.4, -0.1, 0])),
                    self.vec_label(r"\mathbf b_3", P3([0, 0, 2.6], o3), BODY, np.array([0.45, 0.0, 0])))
        qq = VGroup(Text("one vector along b₃:", font_size=TX),
                    Text("which axis is it blind about?", font_size=TX, color=SUNC)).arrange(DOWN, buff=0.2)
        self.fitw(qq, RW - 0.2)
        qq.move_to([RX + 0.4, 1.4, 0])
        rclamp(qq)
        with self.S("Time for a quick check. A vector points along b three. About which axis is it blind?",
                    tone="question") as t:
            self.swap([FadeIn(ax3), FadeIn(l3), FadeIn(qq)], keep=[hd], rt=1.0)
        self.wait(QPAUSE)
        spin = ok(Arc(radius=0.55, start_angle=-30 * D2R, angle=300 * D2R, arc_center=P3([0, 0, 2.0], o3), color=ERR,
                      stroke_width=6).add_tip(tip_length=0.2))
        spin.stretch(0.45, 1)
        ans = Text("about b₃ itself", font_size=TX, color=ERR).move_to([RX + 0.4, -0.2, 0])
        with self.S("About b three itself. A vector carries no information about a rotation about itself.",
                    cite="M&C §5.5.2, p. 207, Eq. (5.114)") as t:
            self.play(Create(spin), FadeIn(ans), run_time=1.5)
        rule = VGroup(Text("directions close together:", font_size=TX, color=WHITE),
                      Text("large error about their", font_size=TX, color=ERR),
                      Text("common direction", font_size=TX, color=ERR)).arrange(DOWN, buff=0.15)
        self.fitw(rule, RW - 0.2)
        rule.move_to([RX + 0.4, -1.9, 0])
        rclamp(rule)
        with self.S("And directions close together give a large error about their common direction.",
                    cite="M&C §5.5.3, pp. 207–208, Eq. (5.120)", tone="key") as t:
            self.play(FadeIn(rule), run_time=1.2)

    # ==================================================================
    # Recap
    # ==================================================================
    def thumbs(self):
        cw = (CX1 - CX0) / 3
        ch = (CY1 - CY0) / 2
        cells = [(CX0 + cw * (i % 3), CY1 - ch * (i // 3 + 1)) for i in range(6)]
        out = []

        def mid(i):
            x0, y0 = cells[i]
            return np.array([x0 + cw / 2, y0 + 0.85 + (ch - 1.0) / 2, 0])

        def cap(i, mob):
            x0, y0 = cells[i]
            self.fitw(mob, cw - 0.15)
            return mob.move_to([x0 + cw / 2, y0 + 0.4, 0])
        # 1: one arrow leaves a spin free; the second fixes it
        c = mid(0) + np.array([-0.4, -0.7, 0])
        g = VGroup(spacecraft(c, self.C0, 0.6), arrow3(c, 1.5 * self.SUN_W, SUNC, sw=6),
                   arrow3(c, 1.5 * self.MAG_W, MAGC, sw=6), ring3(c, self.SUN_W, 1.5 * self.MAG_W, color=BODY))
        out.append(VGroup(g, cap(0, Text("two directions fix A", font_size=TS))))
        # 2: TRIAD, best sensor first
        c = mid(1) + np.array([-0.2, -0.3, 0])
        Tm = triad_frame(self.SUN_W, self.MAG_W)
        g = VGroup(arrow3(c, self.SUN_W, SUNC, 1.3, sw=6), arrow3(c, self.MAG_W, MAGC, 1.3, sw=6),
                   arrow3(c, Tm[:, 1], WHITE, 1.3, sw=5), arrow3(c, Tm[:, 2], WHITE, 1.3, sw=5))
        out.append(VGroup(g, cap(1, Text("best sensor first", font_size=TS))))
        # 3: Wahba's loss curve
        c = mid(2)
        kx, ky = 3.6 / 80.0, 1.6 / LOSS.max()
        pts = [c + np.array([-1.8 + kx * x, -0.8 + ky * y, 0]) for x, y in zip(PHIS, LOSS)]
        g = VGroup(polyline(pts, WHITE, 5), ok(Dot(c + np.array([-1.8 + kx * PHI_BEST, -0.8 + ky * LOSS.min(), 0]),
                                                   radius=0.09, color=SUNC)))
        out.append(VGroup(g, cap(2, MathTex(r"w_i = 1/\sigma_i^2", font_size=MS))))
        # 4: eigenvalue bars
        c = mid(3)
        g = self.eig_bars(LAM4, c[0] - 1.5, c[1] - 0.05, w=0.5, gap=0.3, k=0.75)
        out.append(VGroup(g, cap(3, MathTex(r"\hat q \leftrightarrow \lambda_{\max}", font_size=MS))))
        # 5: the stretched error ellipse
        c = mid(4) + np.array([0, -0.1, 0])
        a, b = ellipse_axes(TH_CLOSE)
        g = VGroup(arrow2(c, c + 1.8 * dirv(10), SUNC, 5), arrow2(c, c + 1.8 * dirv(-10), MAGC, 5),
                   ellipse2(c, 0.42 * a, 0.42 * b, ERR, 5))
        out.append(VGroup(g, cap(4, Text("close → weak axis", font_size=TS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("Two directions that are not parallel fix the attitude. Triad trusts its first vector, so put your best "
               "sensor first. Wahba weights every vector by one over its noise variance.")
        with self.S(txt, cite="M&C §5.1, pp. 184–185; §5.2, p. 186; §5.5.2, p. 206, Eq. (5.112)", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][0], color=SUNC, scale_factor=1.05), run_time=0.9)
            for k in range(1, 3):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)
        txt = ("The q method takes the eigenvector of K with the largest eigenvalue. And directions close together give "
               "a large error about their common direction.")
        with self.S(txt, cite="M&C §5.3.1, p. 188, Eq. (5.23); §5.5.3, pp. 207–208, Eq. (5.120)", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            for k in range(2):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k + 3], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=SUNC),
                     Text("four functions  ·  gnclab check m06.L3", font_size=TX, color=GREY_B),
                     Text("find A from the triads, and the signs of z", font_size=TX, color=GREY_B),
                     Text("derive D5 on paper", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        for k in (1, 2, 3):
            self.fitw(nxt[k], CX1 - CX0 - 0.3)
        txt = ("Next, open the lesson notebook. Write the four functions, and run the lesson check. Find A from the two "
               "triads, and the signs of z, yourself. Then derive D five on paper.")
        with self.S(txt) as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
