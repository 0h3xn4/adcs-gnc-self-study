"""m01.L4 - Attitude kinematics and integration (animated lecture).

Built on the approved L1-L3 lectures (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in L1-L3):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy from the same values the
  narration uses (asserted below);
- after every animation a layout check reports content outside the grid,
  text below the phone minimum sizes and lines thinner than 4.

Examiner rule: this lecture does not write out the 4x3 matrix Xi(q) (lesson
exercise), the rate of q4 in components (derivation D6), any quaternion product
in components, or a measured order slope (the notebook's "write the answer
down before you run it"). It does not answer the lesson's "Check yourself"
questions. It points to them instead. The code below uses the M&C product only
inside asserts (typed from M&C Eq. 2.82a) and never puts it on screen.

Course conventions (M&C): passive attitude matrix, r_B = A_BN r_N, quaternion
scalar LAST, q = [e sin(phi/2); cos(phi/2)], A(q (x) p) = A(q) A(p),
omega = rate of B relative to N in B components, qdot = 1/2 [omega; 0] (x) q.
Every cited narration block is listed in L4_kinematics.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.spatial.transform import Rotation as _Rot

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


def center_of(box):
    return np.array([(box[0] + box[1]) / 2, (box[2] + box[3]) / 2, 0.0])


GREYN = GREY_B                    # reference frame N
C1, C2, C3 = RED, GREEN, BLUE     # body axes 1, 2, 3
VEC = YELLOW                      # rate vector omega, highlights
QV = YELLOW                       # vector part
Q4 = "#58c4dd"                    # scalar part (the course's BLUE accent)

MT = 48
MS = 44
TX = 32
TS = 30
SW = 7

PAUSE = 1.5                       # prediction pause (intended silence)
QPAUSE = 2.5                      # quick-check pause (intended silence)
OVL = 0.3


# ----------------------------------------------------------------------------
# math (numpy only)
# ----------------------------------------------------------------------------

def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def skew(e):
    return np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]], float)


def A_ax(e, th):
    """M&C Eq. (2.108)."""
    e = unit(e)
    return np.cos(th) * np.eye(3) - np.sin(th) * skew(e) + (1 - np.cos(th)) * np.outer(e, e)


def quat(e, phi):
    """M&C Eq. (2.124), scalar last."""
    return np.concatenate([unit(e) * np.sin(phi / 2), [np.cos(phi / 2)]])


def A_q(q):
    """M&C Eq. (2.125), first line."""
    q = np.asarray(q, float)
    v, s = q[:3], q[3]
    return (s * s - v @ v) * np.eye(3) - 2 * s * skew(v) + 2 * np.outer(v, v)


def _otimes(p, q):
    """M&C product, Eq. (2.82a); used in asserts only, never shown."""
    pv, p4, qv, q4 = p[:3], p[3], q[:3], q[3]
    return np.concatenate([p4 * qv + q4 * pv - np.cross(pv, qv), [p4 * q4 - pv @ qv]])


def qdot(q, w):
    """M&C Eq. (3.18): qdot = 1/2 [w; 0] (x) q."""
    return 0.5 * _otimes(np.concatenate([w, [0.0]]), q)


def dq_exact(w, dt):
    """Exact step for constant rate: turn |w| dt about w/|w| (M&C Eqs. 6.60-6.62; Eq. 2.124)."""
    n = np.linalg.norm(w)
    if n < 1e-15:
        return np.array([0, 0, 0, 1.0])
    return quat(w / n, n * dt)


def rk4_step(f, t, x, h):
    """Vallado Eq. (8-6)."""
    k1 = f(t, x)
    k2 = f(t + h / 2, x + h / 2 * k1)
    k3 = f(t + h / 2, x + h / 2 * k2)
    k4 = f(t + h, x + h * k3)
    return x + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)


def r2(x, nd=2):
    return float(np.round(x, nd)) + 0.0


_rng = np.random.default_rng(4)
for _ in range(6):
    _q = unit(_rng.normal(size=4))
    _w = _rng.normal(size=3)
    _qd = qdot(_q, _w)
    _h = 1e-6
    _Ad = (A_q(_q + _h * _qd) - A_q(_q - _h * _qd)) / (2 * _h)
    assert np.allclose(_Ad, -skew(_w) @ A_q(_q), atol=1e-6)            # Eq. (3.18) <-> Eq. (3.3)
    assert abs(_q @ _qd) < 1e-12                                       # Eq. (3.19)
    assert np.allclose(A_q(_otimes(quat(_w, 0.7), _q)), A_ax(_w, 0.7) @ A_q(_q))   # newest turn on the left
    assert np.allclose(A_q(_q), _Rot.from_quat(_q).as_matrix().T)     # independent library (passive = transpose)
    # exact step = matrix exponential of the constant-rate kinematics (independent check)
    _dt = 0.37
    _Om = np.array([[0, _w[2], -_w[1], _w[0]], [-_w[2], 0, _w[0], _w[1]],
                    [_w[1], -_w[0], 0, _w[2]], [-_w[0], -_w[1], -_w[2], 0]])
    assert np.allclose(_Om @ _q, 2 * _qd)
    _ev, _V = np.linalg.eig(0.5 * _Om * _dt)
    _E = (_V @ np.diag(np.exp(_ev)) @ np.linalg.inv(_V)).real
    assert np.allclose(_E @ _q, _otimes(dq_exact(_w, _dt), _q))

# chapter 1: a small turn
W1 = 0.5                                   # rad/s
DT1 = 0.1                                  # s
assert (r2(W1 * DT1, 2), r2(np.degrees(W1 * DT1), 1)) == (0.05, 2.9)
E1 = unit([0.35, 0.25, 1.0])               # rate direction for the chapter-1 picture

# chapter 2: spin about n3 = b3 at 0.5 rad/s; the quaternion point moves at half the rate
W2 = np.array([0, 0, 0.5])
for _ph in np.linspace(0, 4, 9):
    _q = quat([0, 0, 1], _ph)
    _qd = qdot(_q, W2)
    assert abs(_q @ _qd) < 1e-12 and abs(np.linalg.norm(_qd) - 0.25) < 1e-12
    # (q4, q3) circle: velocity = 0.25 * (-sin(ph/2), cos(ph/2)) -> tangent, counter-clockwise
    assert np.allclose([_qd[3], _qd[2]], 0.25 * np.array([-np.sin(_ph / 2), np.cos(_ph / 2)]))

# chapter 3: one exact step
W3 = np.array([0.3, 0.0, 0.4])
DT3 = 0.1
DQ3 = dq_exact(W3, DT3)
assert r2(np.linalg.norm(W3)) == 0.5 and r2(np.linalg.norm(W3) * DT3) == 0.05
assert np.allclose(unit(W3), [0.6, 0, 0.8])
assert np.allclose(np.round(DQ3, 4), [0.0150, 0.0, 0.0200, 0.9997])
assert abs(np.linalg.norm(DQ3) - 1) < 1e-15
for _ in range(4):
    _q = unit(_rng.normal(size=4))
    assert abs(np.linalg.norm(_otimes(DQ3, _q)) - 1) < 1e-14        # product of unit quaternions
assert np.allclose(dq_exact(np.zeros(3), DT3), [0, 0, 0, 1])           # no rate -> identity

# chapter 4: Euler versus RK4 on y' = y, y(0) = 1, h = 1
Y_EU = 1 + 1 * 1.0
Y_RK = rk4_step(lambda t, y: y, 0.0, 1.0, 1.0)
assert (r2(np.e), r2(Y_EU), r2(Y_RK)) == (2.72, 2.0, 2.71)
K_RK = [1.0, 1.5, 1.75, 2.75]                                          # the four slopes
_y = 1.0
assert np.allclose([_y, _y + 0.5 * K_RK[0], _y + 0.5 * K_RK[1], _y + K_RK[2]], K_RK)   # f(y) = y


# chapter 4: plain RK4 on the quaternion with a varying rate (the lesson's omega_fn), dt = 0.5 s
def W_VAR(t):
    return np.array([0.3 * np.cos(2 * t), 0.3 * np.sin(2 * t), 0.1])


DT4, T4 = 0.5, 60.0
_q = np.array([0, 0, 0, 1.0])
NORM4 = [0.0]
NORM4N = [0.0]
_qn = _q.copy()
for _k in range(int(round(T4 / DT4))):
    _q = rk4_step(lambda t, x: qdot(x, W_VAR(t)), _k * DT4, _q, DT4)
    NORM4.append(np.linalg.norm(_q) - 1)
    _qn = rk4_step(lambda t, x: qdot(x, W_VAR(t)), _k * DT4, _qn, DT4)
    _qn = _qn / np.linalg.norm(_qn)
    NORM4N.append(np.linalg.norm(_qn) - 1)
NORM4, NORM4N = np.array(NORM4), np.array(NORM4N)
assert f"{1 + NORM4[-1]:.4f}" == "1.0007" and NORM4.max() < 8e-4 and NORM4.min() > -1e-4
assert np.abs(NORM4N).max() < 1e-14

# chapter 5: coning. omega_B = (a cos Wt, a sin Wt, 0): each component averages to zero over a cycle
CA, CW, NCYC = 0.5, 2.0, 4
CT = 2 * PI / CW * NCYC
_n = 4000 * NCYC
_h = CT / _n
_q = np.array([0, 0, 0, 1.0])
CONE_T = [0.0]
CONE_A = [np.eye(3)]
for _k in range(_n):
    _tm = (_k + 0.5) * _h
    _q = _otimes(dq_exact(np.array([CA * np.cos(CW * _tm), CA * np.sin(CW * _tm), 0]), _h), _q)
    if (_k + 1) % 40 == 0:
        CONE_T.append((_k + 1) * _h)
        CONE_A.append(A_q(_q))
CONE_T = np.array(CONE_T)
_ang = 2 * np.arctan2(np.linalg.norm(_q[:3]), abs(_q[3]))
_ax = unit(_q[:3]) * np.sign(_q[3])
CONE_DEG = round(np.degrees(_ang))
assert CONE_DEG == 44 and abs(_ax[2]) > 0.95                         # about 44 deg, mostly about axis 3
assert np.allclose(np.round(_ax, 2), [0.24, 0.0, 0.97])
_tt = np.linspace(0, 2 * PI / CW, 2001)
assert abs(np.trapezoid(CA * np.cos(CW * _tt), _tt)) < 1e-9 and abs(np.trapezoid(CA * np.sin(CW * _tt), _tt)) < 1e-9
# rotations do not commute: 90 deg about axis 1 then axis 2, and the reverse
_AB = A_ax([0, 1, 0], PI / 2) @ A_ax([1, 0, 0], PI / 2)
_BA = A_ax([1, 0, 0], PI / 2) @ A_ax([0, 1, 0], PI / 2)
assert np.linalg.norm(_AB - _BA) > 1.0


def cone_A(t):
    i = int(np.clip(np.searchsorted(CONE_T, t), 0, len(CONE_T) - 1))
    return CONE_A[i]


# ----------------------------------------------------------------------------
# number formats and helpers (as in L2, L3)
# ----------------------------------------------------------------------------

def fnum(x, d=2):
    x = r2(x, d)
    return ("-" if x < 0 else r"\phantom{-}") + f"{abs(x):.{d}f}"


def colv(vals, d=2, **kw):
    body = r" \\ ".join(fnum(v, d) for v in vals)
    return MathTex(r"\left[\,\begin{array}{r}" + body + r"\end{array}\,\right]", **kw)


# ----------------------------------------------------------------------------
# orthographic 3-D projection (as in L1-L3)
# ----------------------------------------------------------------------------

class View:
    def __init__(self, az=40, el=20):
        self.az, self.el = az * DEGREES, el * DEGREES
        self.s, self.o = 1.0, np.zeros(3)

    def raw(self, v):
        ca, sa, ce, se = np.cos(self.az), np.sin(self.az), np.cos(self.el), np.sin(self.el)
        v = np.asarray(v, float)
        return np.array([-sa * v[0] + ca * v[1], -se * ca * v[0] - se * sa * v[1] + ce * v[2], 0.0])

    def p(self, v):
        return self.o + self.s * self.raw(v)

    def fit(self, pts, box, pad=0.6, smax=3.0):
        P = np.array([self.raw(v) for v in pts])
        w, h = np.ptp(P[:, 0]), np.ptp(P[:, 1])
        bw, bh = box[1] - box[0] - 2 * pad, box[3] - box[2] - 2 * pad
        self.s = min(bw / max(w, 1e-6), bh / max(h, 1e-6), smax)
        c = (P.min(0) + P.max(0)) / 2
        self.o = center_of(box) - self.s * c
        return self


def arrow2(a, b, color, sw=SW, tip=0.24, opacity=1.0):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if np.linalg.norm(b - a) < 0.05:
        b = a + 0.05 * RIGHT
    ar = Arrow(a, b, buff=0, color=color, stroke_width=sw, tip_length=tip,
               max_tip_length_to_length_ratio=0.35, max_stroke_width_to_length_ratio=40)
    if opacity < 1:
        ar.set_opacity(opacity)
    return ar


def place_label(lab, tip, d, gap=0.1):
    n = np.linalg.norm(d[:2])
    d = d / n if n > 1e-3 else UP
    r = 0.5 * (lab.width * abs(d[0]) + lab.height * abs(d[1]))
    lab.move_to(tip + d * (gap + r))


class Vec3(VGroup):
    def __init__(self, view, getv, color, label=None, size=MS, sw=SW, tip=0.24, opacity=1.0,
                 loff=(0, 0, 0), base=None, live=True, text=False):
        super().__init__()
        self.view, self.getv, self.col, self.sw, self.tip, self.op = view, getv, color, sw, tip, opacity
        self.base = base or (lambda: np.zeros(3))
        self.loff = np.array(loff, float)
        self.arrow = arrow2(ORIGIN, RIGHT, color, opacity=opacity)
        self.add(self.arrow)
        if label:
            self.lab = Text(label, font_size=TS, color=color) if text else MathTex(label, font_size=size, color=color)
            self.add(self.lab)
        else:
            self.lab = None
        self.refresh()
        if live:
            self.add_updater(lambda m: m.refresh())

    def refresh(self):
        b0 = np.asarray(self.base(), float)
        v = np.asarray(self.getv(), float)
        a, b = self.view.p(b0), self.view.p(b0 + v)
        op = float(self.arrow.get_stroke_opacity())
        self.arrow.become(arrow2(a, b, self.col, self.sw, self.tip))
        self.arrow.set_opacity(op)
        if self.lab is not None:
            place_label(self.lab, b, b - a)
            self.lab.shift(self.loff)
        return self


def frame3(view, getR, labels, colors, length=1.0, sw=SW, opacity=1.0, loffs=None, live=True, size=MS):
    loffs = loffs or [(0, 0, 0)] * 3
    return VGroup(*[Vec3(view, (lambda i=i: length * np.asarray(getR())[i]), colors[i], labels[i] or None,
                         size=size, sw=sw, opacity=opacity, loff=loffs[i], live=live) for i in range(3)])


def band_title(text):
    t = Text(text, font_size=38, weight="BOLD", color=WHITE)
    t.move_to([0, (HEAD_Y0 + HEAD_Y1) / 2, 0])
    t.is_heading = True
    return t


# ----------------------------------------------------------------------------
# the lecture
# ----------------------------------------------------------------------------

class Lecture(LectureScene):
    lecture_id = "m01.L4"
    title = "Attitude kinematics and integration"

    # -- checks (as in L1-L3) -------------------------------------------------------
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
                        P = m.points
                        if P[:, 0].min() < CX0 - 0.05 or P[:, 0].max() > CX1 + 0.05 or \
                                P[:, 1].min() < CY0 - 0.05 or P[:, 1].max() > CY1 + 0.05:
                            self._find(f"layout: a {type(m).__name__} leaves the content area "
                                       f"(x {P[:, 0].min():.2f}..{P[:, 0].max():.2f}, y {P[:, 1].min():.2f}..{P[:, 1].max():.2f})")
                    if m.get_stroke_width() > 0 and float(np.max(m.get_stroke_opacities())) > 0.05 \
                            and m.get_stroke_width() < 3.9 and float(np.max(m.get_fill_opacities())) < 0.05:
                        self._find(f"layout: a {type(m).__name__} has stroke {m.get_stroke_width():.1f} < 4")
                for s in m.submobjects:
                    walk(s, small_ok)
            walk(top)

    # -- timing helpers (as in L1-L3) ------------------------------------------------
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

    # -- small drawing helpers -------------------------------------------------
    @staticmethod
    def seg(a, b, color, sw=5):
        a, b = np.asarray(a, float), np.asarray(b, float)
        if np.linalg.norm(b - a) < 0.03:
            return VMobject()
        return Line(a, b, color=color, stroke_width=sw)

    def axis_view(self, box, mats, extra=(), pad=0.5, az=35, el=20):
        v = View(az, el)
        pts = [np.zeros(3)] + [1.2 * np.eye(3)[i] for i in range(3)] + [np.asarray(x, float) for x in extra]
        for M in mats:
            pts += [M[i] for i in range(3)]
        return v.fit(pts, box, pad=pad)

    def qdot_eq(self, size=MT, color=WHITE):
        return MathTex(r"\dot{\mathbf q}", "=", r"\tfrac12", r"\begin{bmatrix}\boldsymbol\omega\\ 0\end{bmatrix}",
                       r"\otimes", r"\mathbf q", font_size=size, color=color)

    def exact_eq(self, size=MT):
        return VGroup(
            MathTex(r"\delta\mathbf q = \begin{bmatrix}\mathbf e\,\sin(\varphi/2)\\ \cos(\varphi/2)\end{bmatrix}", font_size=size),
            MathTex(r"\mathbf q_{+} = \delta\mathbf q\otimes\mathbf q", font_size=size, color=VEC),
        ).arrange(DOWN, buff=0.4)

    def construct(self):
        self.intro()
        self.ch_rates()
        self.ch_quat()
        self.ch_exact()
        self.ch_rk4()
        self.ch_coning()
        self.ch_recap()

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 1 · about 9 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.4, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.mark_small(card[0])

        fact = VGroup(Text("Draper Lab report for NASA, 1973:", font_size=TS, color=GREY_B),
                      Text("strapdown system in an Apollo gimbal fixture", font_size=TS, color=GREY_B)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        fact.align_to([CX0 + 0.4, 0, 0], LEFT).move_to([fact.get_center()[0], -0.05, 0])

        def box(lines, col, x):
            t = VGroup(*[Text(s, font_size=TS, color=col) for s in lines]).arrange(DOWN, buff=0.1)
            r = RoundedRectangle(width=t.width + 0.5, height=t.height + 0.45, corner_radius=0.12,
                                 stroke_color=col, stroke_width=5)
            return VGroup(r, t).move_to([x, -1.95, 0])
        b1 = box(["gyros", "on the body"], VEC, -5.0)
        b2 = box(["attitude", "algorithm"], WHITE, 0.0)
        b3 = box(["quaternion", "q"], Q4, 5.0)
        a12 = arrow2(b1.get_right() + 0.12 * RIGHT, b2.get_left() + 0.12 * LEFT, VEC, 6, 0.24)
        a23 = arrow2(b2.get_right() + 0.12 * RIGHT, b3.get_left() + 0.12 * LEFT, Q4, 6, 0.24)
        l12 = VGroup(Text("gyro", font_size=TS, color=VEC), Text("data", font_size=TS, color=VEC)
                      ).arrange(DOWN, buff=0.08).next_to(a12, UP, buff=0.15)
        l23 = Text("100 per s", font_size=TS, color=Q4).next_to(a23, UP, buff=0.15)
        txt = ("Welcome to lesson four, the last lesson of Module one. In a NASA test program at the Draper "
               "Laboratory, a strapdown system sat in an Apollo gimbal fixture. Its attitude algorithm "
               "updated a quaternion, and in key tests it ran one hundred times a second.")
        with self.S(txt, cite="Blaha & Gilmore 1973, NASA CR-135484, Abstract p. v; §5.2.2.a, p. 5-15") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(fact), FadeIn(b1), run_time=1.5)
            self.at(t, T[2][0])
            self.play(GrowArrow(a12), FadeIn(l12), FadeIn(b2), run_time=1.3)
            self.play(GrowArrow(a23), FadeIn(l23), FadeIn(b3), run_time=1.3)

        txt = ("In a strapdown system, the gyros are attached to the body. On spacecraft, gyros are almost always used this "
               "way. So the computer gets rates, or their integrals, and it has to work out the attitude. That is this lesson.")
        with self.S(txt, cite="M&C §4.7, p. 140") as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(b1, color=VEC, scale_factor=1.08), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Indicate(VGroup(a12, b2, a23), color=WHITE, scale_factor=1.05), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Circumscribe(b3, color=Q4, stroke_width=5, buff=0.1), run_time=1.4)

        # where we are ------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is where you are. Module one, lesson four. Lesson three gave you the quaternion as a snapshot. "
               "Now you make it move. Module two adds the torques, and in Module six this step runs inside the "
               "attitude filter.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[3], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Indicate(lessons[2], color=WHITE, scale_factor=1.08), run_time=1.5)
            self.at(t, T[4][0])
            self.play(Circumscribe(mods[1], color=YELLOW, stroke_width=5, buff=0.1), run_time=1.4)
            self.play(Circumscribe(mods[5], color=YELLOW, stroke_width=5, buff=0.1), run_time=1.4)

        # recap of lesson 3 -----------------------------------------------------
        h_back = band_title("From lesson 3")
        th = self.l3_thumbs()
        txt = ("Let's look back at lesson three. The quaternion is the axis times the sine of half the angle, "
               "with the cosine last. q and minus q are the same attitude. And with the book's product, "
               "quaternions chain like matrices, with the newest turn on the left.")
        with self.S(txt, cite="M&C §2.9.3, pp. 45, 47, Eqs. (2.124), (2.133)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals -----------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ write $\dot{\mathbf q}$ from the body rate $\boldsymbol\omega$", font_size=MS),
            Tex(r"2 $\,\cdot\,$ take one exact step for a constant rate", font_size=MS),
            Tex(r"3 $\,\cdot\,$ take an RK4 step for a varying rate, and keep $\|\mathbf q\| = 1$", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        if goals.width > CX1 - CX0 - 0.3:
            goals.scale_to_fit_width(CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, write the rate of the quaternion from the body rate. "
               "Second, take one exact step when the rate is constant. Third, take a Runge Kutta step when the rate "
               "varies, and keep the norm at one.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["Rates in, attitude out", "How the quaternion moves", "One exact step",
                        "RK4 for a changing rate", "Coning: a preview", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l3_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.75, 0])

        def cap(i, mob):
            if mob.width > cw - 0.15:
                mob.scale_to_fit_width(cw - 0.15)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.2, 0])

        def circ_pic(i, pts):
            c = mid(i)
            r = 1.35
            g = VGroup(Circle(r, color=GREY_B, stroke_width=4).move_to(c),
                       Line(c + (r + 0.2) * LEFT, c + (r + 0.2) * RIGHT, color=GREY_B, stroke_width=4))
            for a, col in pts:
                p = c + r * np.array([np.cos(a), np.sin(a), 0])
                g.add(Line(c, p, color=col, stroke_width=5), Dot(p, radius=0.11, color=col))
            return g
        out.append(VGroup(circ_pic(0, [(PI / 3, WHITE)]),
                          cap(0, MathTex(r"\mathbf q = \begin{bmatrix}\mathbf e\sin(\varphi/2)\\ "
                                         r"\cos(\varphi/2)\end{bmatrix}", font_size=MS))))
        out[0][1].move_to([CX0 + cw / 2, -2.1, 0])
        out.append(VGroup(circ_pic(1, [(PI / 3, WHITE), (PI / 3 + PI, RED)]),
                          cap(1, MathTex(r"A(-\mathbf q) = A(\mathbf q)", font_size=MS))))
        g = MathTex(r"\mathbf q_{CN} = \mathbf q_{CB}\otimes\mathbf q_{BN}", font_size=MS, color=VEC).move_to(mid(2))
        if g.width > cw - 0.3:
            g.scale_to_fit_width(cw - 0.3)
        out.append(VGroup(g, cap(2, Text("newest turn: left", font_size=TS))))
        return out

    # ==================================================================
    # 1 · Rates in, attitude out
    # ==================================================================
    def ch_rates(self):
        h = self.heading("1 · Rates in, attitude out")
        ph = ValueTracker(30.0)
        getR = lambda: A_ax(E1, ph.get_value() * DEGREES)
        mats = [A_ax(E1, s) for s in np.linspace(0, 120 * DEGREES, 7)]
        v = self.axis_view(LBOX, mats, extra=[1.5 * E1], pad=0.5)
        N = frame3(v, lambda: np.eye(3), [None] * 3, [GREYN] * 3, sw=5)
        B = frame3(v, getR, [r"\mathbf b_1", r"\mathbf b_2", r"\mathbf b_3"], [C1, C2, C3], sw=6,
                   loffs=[(0, 0, 0), (0, 0, 0), (-0.22, 0, 0)])
        wv = Vec3(v, lambda: 1.5 * E1, VEC, r"\boldsymbol\omega", sw=8, tip=0.28, live=False)
        wv.set_z_index(3)
        gy = VGroup(Text("gyro:", font_size=TX, color=WHITE), MathTex(r"\boldsymbol\omega", font_size=MT, color=VEC)
                    ).arrange(RIGHT, buff=0.25).move_to([RX, 1.4, 0])
        att = VGroup(Text("attitude:", font_size=TX, color=WHITE), MathTex(r"?", font_size=MT, color=VEC)
                     ).arrange(RIGHT, buff=0.25).move_to([RX, -0.2, 0])
        txt = ("Your spacecraft's rate gyros measure how fast the body turns. They do not tell you where it points. "
               "So how do you get from rate to attitude?")
        with self.S(txt, cite="M&C §4.7, p. 140", tone="question") as t:
            T = self.sent_times(t, txt, "question")
            self.swap([FadeIn(h), FadeIn(N), FadeIn(B)], rt=1.0)
            self.play(GrowArrow(wv.arrow), FadeIn(wv.lab), FadeIn(gy), run_time=1.2)
            self.play(ph.animate(rate_func=linear).set_value(55), run_time=max(1.5, T[1][1] - (self.renderer.time - t.start)))
            self.at(t, T[2][0])
            self.play(FadeIn(att), run_time=1.0)
        self.wait(PAUSE)

        kin = VGroup(Text("kinematics", font_size=TX, color=GREEN, weight="BOLD"),
                     Text("no forces, no torques", font_size=TS, color=WHITE)).arrange(DOWN, buff=0.15)
        dyn = VGroup(Text("dynamics", font_size=TX, color=GREY_B, weight="BOLD"),
                     Text("adds the torques: Module 2", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.15)
        kd = VGroup(kin, dyn).arrange(DOWN, buff=0.6).move_to([RX, 0.4, 0])
        txt = ("This is kinematics. It describes the motion, without any forces or torques. Those come with "
               "dynamics, in Module two.")
        with self.S(txt, cite="M&C Ch. 3, p. 67") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(kin)], keep=[h, N, B, wv], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(dyn), run_time=1.0)

        wdef = VGroup(MathTex(r"\boldsymbol\omega", font_size=56, color=VEC),
                      Text("rate of B relative to N", font_size=TX),
                      Text("components in B", font_size=TX, color=C3)).arrange(DOWN, buff=0.3).move_to([RX, 0.6, 0])
        txt = ("The rate vector, omega, is the rate of the body frame, B, relative to N. And its components are "
               "written in B. Watch the body turn about it.")
        with self.S(txt, cite="M&C §3.1.1, p. 69, Eq. (3.4); §3.2, p. 71") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(wdef[0]), FadeIn(wdef[1])], keep=[h, N, B, wv], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(wdef[2]), Indicate(B, color=WHITE, scale_factor=1.05), run_time=1.3)
            self.at(t, T[2][0])
            self.play(ph.animate(rate_func=linear).set_value(80), run_time=max(1.5, t.remaining - 0.3))

        # small step
        ghost = frame3(v, lambda: A_ax(E1, 80 * DEGREES), [None] * 3, [C1, C2, C3], sw=4, opacity=0.35, live=False)
        ghost.audit_ok = True
        f1 = MathTex(r"A(t+\Delta t) \approx\ \ ", r"\big(I - [\boldsymbol\omega\Delta t\times]\big)", r"\ \ A(t)",
                     font_size=MS)
        # Two lines: one line at font 44 is wider than the right box.
        f1[1].next_to(f1[0], DOWN, buff=0.3).align_to(f1[0], LEFT).shift(0.5 * RIGHT)
        f1[2].next_to(f1[1], RIGHT, buff=0.12)
        f1.move_to([RX, 1.95, 0])
        assert f1.get_right()[0] <= RBOX[1] and f1.get_left()[0] >= RBOX[0] and f1.get_bottom()[1] > 1.15
        f2 = MathTex(r"\dot A = -[\boldsymbol\omega\times]\,A", font_size=56, color=VEC).move_to([RX, -0.6, 0])
        arr = arrow2([RX, 0.95, 0], [RX, 0.0, 0], WHITE, 6, 0.24)
        lim = Tex(r"$\Delta t \to 0$", font_size=MS).next_to(arr, RIGHT, buff=0.25)
        txt = ("Now zoom in on one short step, delta t. The body turns by a small angle vector, omega times delta t. "
               "From lesson one, a small turn is the identity, minus a cross product matrix. Let the step shrink to "
               "zero, and you get the rate of A B N.")
        with self.S(txt, cite="M&C §3.1.1, pp. 68–69, Eqs. (3.1)–(3.4)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ghost)], keep=[h, N, B, wv], rt=1.0)
            self.play(ph.animate(rate_func=smooth).set_value(105), run_time=1.6)
            self.at(t, T[2][0])
            self.play(FadeIn(f1), run_time=1.5)
            self.at(t, T[3][0])
            self.play(GrowArrow(arr), FadeIn(lim), run_time=1.0)
            self.play(Write(f2), run_time=1.5)

        lab = Text("newest turn: on the left", font_size=TS, color=VEC).move_to([RX, -2.2, 0])
        box_ = SurroundingRectangle(f1[1], color=VEC, stroke_width=5, buff=0.13)
        txt = ("In plain words, the new attitude is the old one, with one small turn stacked on top. It goes on the "
               "left, because it is the newest turn, just as in a chain of matrices.")
        with self.S(txt, cite="M&C §3.1.1, p. 68, Eq. (3.1); §2.4, p. 27, Eq. (2.47)", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(Create(box_), Indicate(B, color=WHITE, scale_factor=1.05), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(lab), run_time=1.2)

        nums = VGroup(MathTex(r"\|\boldsymbol\omega\| = 0.5\ \mathrm{rad/s}", font_size=MT),
                      MathTex(r"\Delta t = 0.1\ \mathrm{s}", font_size=MT),
                      MathTex(rf"\|\boldsymbol\omega\|\,\Delta t = {W1 * DT1:.2f}\ \mathrm{{rad}} \approx "
                              rf"{np.degrees(W1 * DT1):.1f}^\circ", font_size=MT, color=VEC)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to([RX, 0.4, 0])
        txt = ("Let's compute one step. The rate is zero point five radians per second, and the step is zero point "
               "one seconds. So the small turn is zero point zero five radians, about three degrees.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(nums[0])], keep=[h, N, B, wv, ghost], rt=1.0)
            self.at(t, T[1][0] + 1.6)
            self.play(FadeIn(nums[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(nums[2]), run_time=1.2)

        keyf = MathTex(r"\dot A = -[\boldsymbol\omega\times]\,A", font_size=56, color=VEC).move_to([RX, -2.2, 0])
        with self.S("The rate of the attitude matrix is minus the cross product matrix of omega, times the matrix "
                    "itself. Body rates drive the attitude.", cite="M&C §3.1.1, pp. 68–69, Eqs. (3.3), (3.4)",
                    tone="key") as t:
            self.swap([FadeIn(keyf)], keep=[h, N, B, wv, ghost, nums], rt=1.0)
            self.seq(t, [(Circumscribe(keyf, color=VEC, stroke_width=5, buff=0.2), 2.0)])

    # ==================================================================
    # 2 · How the quaternion moves
    # ==================================================================
    def ch_quat(self):
        h = self.heading("2 · How the quaternion moves")
        q0 = VGroup(MathTex(r"\mathbf q =", font_size=MT), MathTex(r"\begin{bmatrix}\mathbf q_v\\ q_4\end{bmatrix}",
                                                                   font_size=MT)).arrange(RIGHT, buff=0.2)
        q0.move_to([-3.0, 0.3, 0])
        qq = MathTex(r"\dot{\mathbf q} = \;?", font_size=56, color=VEC).move_to([3.0, 0.3, 0])
        with self.S("You store a quaternion, not a matrix. So how does q move?", tone="question") as t:
            self.swap([FadeIn(h), FadeIn(q0)], rt=1.0)
            self.seq(t, [(FadeIn(qq), 1.0)])
        self.wait(PAUSE)

        s1 = MathTex(r"\delta\mathbf q \approx \begin{bmatrix}\boldsymbol\omega\Delta t/2\\ 1\end{bmatrix}",
                     font_size=MT).move_to([-3.4, 1.2, 0])
        s2 = MathTex(r"\mathbf q(t+\Delta t) = \delta\mathbf q\otimes\mathbf q(t)", font_size=MT).move_to([2.6, 1.2, 0])
        eq = self.qdot_eq(56).move_to([0, -1.2, 0])
        arr = arrow2([0, 0.35, 0], [0, -0.35, 0], WHITE, 6, 0.24)
        txt = ("Use the same trick. As a quaternion, the small turn is half of omega delta t, with a one at the "
               "bottom. It is the newest turn, so it goes on the left. Then let delta t shrink to zero.")
        with self.S(txt, cite="M&C §2.10, p. 59, Eq. (2.184); §3.2.1, p. 71, Eqs. (3.16)–(3.18)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(s1)], keep=[h], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(s2), run_time=1.3)
            self.at(t, T[2][0])
            self.play(GrowArrow(arr), Write(eq), run_time=1.8)

        lin = Text("linear in q", font_size=TX, color=GREEN).move_to([-3.2, -2.6, 0])
        none_ = Text("no sine, no cosine, no division", font_size=TX, color=GREEN).move_to([2.2, -2.6, 0])
        txt = ("This is the quaternion kinematic equation. It is linear in q. And look closely. There is no sine, "
               "no cosine, and nothing to divide by.")
        with self.S(txt, cite="M&C §3.2.1, p. 71, Eq. (3.18)") as t:
            T = self.sent_times(t, txt)
            self.swap([eq.animate.move_to([0, 1.3, 0])], keep=[h, eq], rt=1.2)
            self.play(FadeIn(lin), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(none_), run_time=1.2)

        eul = VGroup(Text("Euler angle rates (lesson 2):", font_size=TX, color=RED),
                     Text("two can become infinite at gimbal lock", font_size=TX, color=RED)).arrange(DOWN, buff=0.15)
        eul.move_to([0, -0.6, 0])
        txt = ("Compare that with the Euler angle rates of lesson two. At gimbal lock, two of them can become infinitely large. "
               "This equation has no such point.")
        with self.S(txt, cite="M&C §3.2.5, p. 75, Eqs. (3.38)–(3.39); §3.2.1, p. 71, Eq. (3.18)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(eul), run_time=1.3)
            self.at(t, T[2][0])
            self.play(Indicate(eq, color=GREEN, scale_factor=1.06), run_time=1.5)

        xi = MathTex(r"\dot{\mathbf q} = \tfrac12\,\Xi(\mathbf q)\,\boldsymbol\omega", font_size=MT).move_to([-2.6, -0.6, 0])
        xil = VGroup(Text("a 4 × 3 matrix:", font_size=TS, color=GREY_B),
                     Text("write it out (lesson)", font_size=TS, color=VEC)).arrange(DOWN, buff=0.12)
        xil.move_to([3.0, -0.6, 0])
        d6 = Text("derivation D6: the rate of q4", font_size=TX, color=VEC).move_to([0, -2.4, 0])
        txt = ("It is also linear in omega, through a four by three matrix. Writing that matrix out is your exercise "
               "in the lesson. And derivation D six asks for the rate of q four.")
        with self.S(txt, cite="M&C §3.2.1, p. 71, Eq. (3.20)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(xi)], keep=[h, eq], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(xil), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(d6), run_time=1.0)

        # the half-angle circle: spin about n3
        ph = ValueTracker(0.0)                         # body angle, deg
        getR = lambda: A_ax([0, 0, 1], ph.get_value() * DEGREES)
        mats = [A_ax([0, 0, 1], s) for s in np.linspace(0, TAU, 13)]
        v = self.axis_view((CX0, -0.9, -1.2, CY1), mats, extra=[[0, 0, 1.75]], pad=0.3)
        N = frame3(v, lambda: np.eye(3), [None] * 3, [GREY_D] * 3, sw=5)
        B = frame3(v, getR, [r"\mathbf b_1", r"\mathbf b_2", None], [C1, C2, C3], sw=6)
        wv = Vec3(v, lambda: np.array([0, 0, 1.35]), VEC, r"\boldsymbol\omega", sw=7, tip=0.26, live=False)
        cc = np.array([2.6, -0.6, 0])
        Rc = 1.5
        L = Rc + 0.35
        axes_ = VGroup(Line(cc + L * LEFT, cc + L * RIGHT, color=GREY_B, stroke_width=4),
                       Line(cc + L * DOWN, cc + (Rc + 0.95) * UP, color=GREY_B, stroke_width=4))
        circ = Circle(Rc, color=GREY_B, stroke_width=4).move_to(cc)
        xl = MathTex("q_4", font_size=MS, color=Q4).next_to(axes_[0].get_end(), DOWN, buff=0.12)
        yl = MathTex("q_3", font_size=MS, color=QV).next_to(axes_[1].get_end(), RIGHT, buff=0.15)
        static = VGroup(axes_, circ, xl, yl)

        def P():
            hh = ph.get_value() * DEGREES / 2
            return cc + Rc * np.array([np.cos(hh), np.sin(hh), 0])

        def tangent():
            hh = ph.get_value() * DEGREES / 2
            qd = qdot(quat([0, 0, 1], 2 * hh), W2)
            d = np.array([qd[3], qd[2], 0]) * 3.0          # q4 -> x, q3 -> y, scaled for display
            return arrow2(P(), P() + d, VEC, 7, 0.24)
        rad = always_redraw(lambda: self.seg(cc, P(), WHITE, 5))
        dot = always_redraw(lambda: Dot(P(), radius=0.13, color=WHITE))
        tan = always_redraw(tangent)
        tl = MathTex(r"\dot{\mathbf q}", font_size=MS, color=VEC)
        def tl_pos():
            hh = ph.get_value() * DEGREES / 2
            rad_ = np.array([np.cos(hh), np.sin(hh), 0])
            tng = np.array([-np.sin(hh), np.cos(hh), 0])
            return P() + 0.375 * tng + 0.45 * rad_        # outside the circle, beside the arrow middle
        tl.add_updater(lambda m: m.move_to(tl_pos()))
        rd1 = always_redraw(lambda: MathTex(rf"\varphi = {int(round(ph.get_value())):d}^\circ", font_size=MS)
                            .move_to([-4.9, -2.0, 0]))
        rd2 = always_redraw(lambda: MathTex(rf"\varphi/2 = {int(round(ph.get_value() / 2)):d}^\circ", font_size=MS,
                                            color=QV).move_to([-2.3, -2.0, 0]))
        txt = ("Here is a picture of it. The body spins about n three, at zero point five radians per second. "
               "On the circle, q moves at half the angle. And its velocity is always tangent to the circle.")
        with self.S(txt, cite="M&C §2.9.3, p. 45, Eq. (2.124); §3.2.1, p. 71, Eqs. (3.18), (3.19)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(N), FadeIn(B), FadeIn(wv), FadeIn(static), FadeIn(rad), FadeIn(dot), FadeIn(rd1),
                       FadeIn(rd2)], keep=[h], rt=1.2)
            self.play(ph.animate(rate_func=linear).set_value(90), run_time=max(1.5, T[2][0] - (self.renderer.time - t.start)))
            tan.update()
            tl.update()
            self.play(FadeIn(tan), FadeIn(tl), run_time=0.8)
            self.play(ph.animate(rate_func=linear).set_value(240), run_time=max(2.0, t.remaining - 0.3))

        qn = Text("length of q?", font_size=TX, color=VEC).move_to([2.6, 2.45, 0])
        with self.S("Here is a question for you. If the velocity is always tangent, what happens to the length of q?",
                    tone="question") as t:
            self.seq(t, [(FadeIn(qn), 1.0)])
        self.wait(PAUSE)

        cons = MathTex(r"\mathbf q^T\dot{\mathbf q} = 0 \ \Rightarrow\ \|\mathbf q\| = 1", font_size=MS, color=GREEN)
        cons.move_to([2.6, 2.45, 0])
        cy = Text("Check yourself, question 3", font_size=TS, color=GREY_B).move_to([-3.6, -2.65, 0])
        txt = ("It stays at one. The dot product of q and q dot is zero, so the exact solution never leaves the "
               "unit sphere. A numerical integrator only approximates it. Why plain Euler steps make the norm grow "
               "is question three of the self check in the lesson.")
        with self.S(txt, cite="M&C §3.2.1, p. 71, Eq. (3.19)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(qn), FadeIn(cons), run_time=1.2)
            self.play(ph.animate(rate_func=linear).set_value(360), Indicate(circ, color=GREEN, scale_factor=1.0),
                      run_time=2.0)
            self.at(t, T[3][0])
            self.play(FadeOut(rd1), FadeOut(rd2), FadeIn(cy), run_time=1.0)

        keyf = self.qdot_eq(MT, VEC).move_to([-3.6, -2.15, 0])
        with self.S("q dot is one half of omega times q, with the book's product. It is linear, and it keeps the "
                    "norm.", cite="M&C §3.2.1, p. 71, Eqs. (3.18), (3.19)", tone="key") as t:
            self.swap([FadeIn(keyf)], keep=[h, N, B, wv, static, rad, dot, tan, tl], rt=1.0)
            self.seq(t, [(Circumscribe(keyf, color=VEC, stroke_width=5, buff=0.15), 2.0)])

    # ==================================================================
    # 3 · One exact step
    # ==================================================================
    def ch_exact(self):
        h = self.heading("3 · One exact step")
        E3 = unit(W3)
        ph = ValueTracker(0.0)
        getR = lambda: A_ax(E3, ph.get_value() * DEGREES)
        mats = [A_ax(E3, s) for s in np.linspace(0, 70 * DEGREES, 5)]
        v = self.axis_view(LBOX, mats, extra=[1.6 * E3], pad=0.5)
        N = frame3(v, lambda: np.eye(3), [None] * 3, [GREY_D] * 3, sw=5)
        ghost = frame3(v, lambda: np.eye(3), [None] * 3, [C1, C2, C3], sw=4, opacity=0.35, live=False)
        ghost.audit_ok = True
        B = frame3(v, getR, [r"\mathbf b_1", r"\mathbf b_2", r"\mathbf b_3"], [C1, C2, C3], sw=6)
        wv = Vec3(v, lambda: 1.6 * E3, VEC, r"\boldsymbol\omega", sw=8, tip=0.28, live=False)

        def trace():
            p = ph.get_value() * DEGREES
            if p < 0.05:
                return VMobject()
            pts = [v.p(0.8 * A_ax(E3, s)[1]) for s in np.linspace(0, p, 30)]
            return VMobject(stroke_color=C2, stroke_width=5, stroke_opacity=0.8, fill_opacity=0).set_points_smoothly(pts)
        tr = always_redraw(trace)
        cst = Text("ω constant over Δt", font_size=TX, color=VEC).move_to([RX, 2.0, 0])
        txt = ("The gyros give you one rate per step. If the rate is constant over the step, do you need an "
               "approximation at all?")
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(h), FadeIn(N), FadeIn(B), FadeIn(ghost)], rt=1.0)
            self.seq(t, [([GrowArrow(wv.arrow), FadeIn(wv.lab), FadeIn(cst)], 1.2)])
        self.wait(PAUSE)

        ax = VGroup(MathTex(r"\mathbf e = \boldsymbol\omega/\|\boldsymbol\omega\|", font_size=MS),
                    MathTex(r"\varphi = \|\boldsymbol\omega\|\,\Delta t", font_size=MS)).arrange(DOWN, buff=0.3)
        ax.move_to([RX, 1.2, 0])
        ex = self.exact_eq(MS).move_to([RX, -1.35, 0])
        txt = ("No. With a constant rate, the body turns about one fixed axis, the direction of omega. The angle is "
               "the length of omega, times delta t. So build that turn as a quaternion, as in lesson three, and put "
               "it on the left.")
        with self.S(txt, cite="Solà 2017, §4.6.2, p. 51, Eq. (228); "
                              "M&C §6.2.2, pp. 251–252, Eqs. (6.60)–(6.62); Eq. (2.124)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ax[0])], keep=[h, N, B, ghost, wv], rt=1.0)
            self.add(tr)
            self.play(ph.animate(rate_func=smooth).set_value(70), run_time=2.0)
            self.at(t, T[2][0])
            self.play(FadeIn(ax[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(ex[0]), run_time=1.2)
            self.play(FadeIn(ex[1]), run_time=1.0)

        mekf = VGroup(Text("M&C, multiplicative EKF:", font_size=TS, color=GREY_B),
                      Text("propagation step", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.12)
        mekf.move_to([RX, 2.3, 0])
        txt = ("Markley and Crassidis propagate the quaternion with this step, in their multiplicative Kalman "
               "filter, driven by the estimated rate.")
        with self.S(txt, cite="M&C §6.2.1, p. 240; §6.2.2, pp. 251–252, Eqs. (6.60)–(6.62)") as t:
            self.swap([FadeIn(mekf)], keep=[h, N, B, ghost, wv, tr, ex], rt=1.0)
            self.seq(t, [(Indicate(ex[1], color=VEC, scale_factor=1.08), 1.5)])

        nums = VGroup(MathTex(r"\boldsymbol\omega = (0.3,\ 0,\ 0.4)\ \mathrm{rad/s}", font_size=MS),
                      MathTex(rf"\|\boldsymbol\omega\| = {np.linalg.norm(W3):.1f},\ \ \Delta t = {DT3:.1f}\ \mathrm{{s}}",
                              font_size=MS),
                      MathTex(rf"\varphi = {np.linalg.norm(W3) * DT3:.2f}\ \mathrm{{rad}}", font_size=MS)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        nums.move_to([-3.3, 0.9, 0])
        dqg = VGroup(MathTex(r"\delta\mathbf q =", font_size=MT, color=VEC), colv(DQ3, d=4, font_size=MT, color=VEC)
                     ).arrange(RIGHT, buff=0.25).move_to([3.3, 0.2, 0])
        txt = ("Let's compute one step. Omega is zero point three, zero, and zero point four radians per second. Its "
               "length is zero point five. With a step of zero point one seconds, the angle is zero point zero five "
               "radians. And delta q is zero point zero one five, zero, zero point zero two, and just under "
               "one.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(nums[0])], keep=[h], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(nums[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(nums[2]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(dqg), run_time=1.2)

        nrm = MathTex(r"\|\delta\mathbf q\| = 1,\ \ \|\mathbf q\| = 1\ \Rightarrow\ \|\delta\mathbf q\otimes\mathbf q\| = 1",
                      font_size=MS, color=GREEN).move_to([0, -2.3, 0])
        txt = ("And here is the bonus. Delta q and q both have length one. Their product has length one too. So "
               "the norm stays at one, by construction.")
        with self.S(txt, cite="Solà 2017, §4.6.2, p. 52", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(Indicate(dqg[1], color=VEC, scale_factor=1.06), run_time=1.3)
            self.at(t, T[2][0])
            self.play(FadeIn(nrm), run_time=1.3)

        zero = MathTex(r"\boldsymbol\omega = \mathbf 0:\quad \mathbf e = \boldsymbol\omega/\|\boldsymbol\omega\| = \;?",
                       font_size=MT, color=VEC).move_to([0, 1.0, 0])
        with self.S("Time for a quick check. What goes wrong in this step when omega is zero?", tone="question") as t:
            self.swap([FadeIn(zero)], keep=[h], rt=1.2)
        self.wait(QPAUSE)

        div = Text("divides by zero", font_size=TX, color=RED).move_to([0, -0.2, 0])
        idq = VGroup(Tex(r"no rate, no turn:\ \ $\delta\mathbf q$ =", font_size=MS, color=GREEN),
                     colv([0, 0, 0, 1], d=0, font_size=MS, color=GREEN)).arrange(RIGHT, buff=0.25)
        idq.move_to([0, -1.9, 0])
        txt = ("The axis is omega divided by its length, and that divides by zero. Yet no rate means no turn at "
               "all, which is the identity quaternion. The lesson tells you to watch this case.")
        with self.S(txt, cite="M&C §2.7, p. 39, Eq. (2.90); §2.9.3, p. 45, Eq. (2.124)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(div), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(idq), run_time=1.2)
            keyf = self.exact_eq(MS)
            keyf.arrange(RIGHT, buff=0.8).move_to([0, 1.0, 0])
            with self.key_after(t, "For a constant rate, turn by the length of omega times delta t, about the "
                                   "direction of omega, and compose on the left. It is exact, and it keeps the norm.",
                                cite="M&C §6.2.2, pp. 251–252, Eqs. (6.60)–(6.62); Solà 2017, pp. 51–52") as t2:
                self.swap([FadeIn(keyf)], keep=[h, div, idq], rt=1.0)
                self.seq(t2, [(Circumscribe(keyf, color=VEC, stroke_width=5, buff=0.2), 2.0)])

    # ==================================================================
    # 4 · RK4 for a changing rate
    # ==================================================================
    def ch_rk4(self):
        h = self.heading("4 · RK4 for a changing rate")
        # plot of y' = y on [0, 1]
        X0, X1, Y0p, Y1p = -5.95, -1.9, -2.25, 2.4
        y_lo, y_hi = 0.8, 3.0

        def P(t, y):
            return np.array([X0 + (X1 - X0) * t, Y0p + (Y1p - Y0p) * (y - y_lo) / (y_hi - y_lo), 0])
        sx = (X1 - X0)
        sy = (Y1p - Y0p) / (y_hi - y_lo)
        axes_ = VGroup(Line(P(0, y_lo), P(1.08, y_lo), color=GREY_B, stroke_width=4),
                       Line(P(0, y_lo), P(0, y_hi), color=GREY_B, stroke_width=4))
        tl = VGroup(MathTex("t", font_size=MS).next_to(P(0, y_lo), DOWN, buff=0.12),
                    MathTex("t+h", font_size=MS).next_to(P(1, y_lo), DOWN, buff=0.12))
        tl[0].shift(0.0 * RIGHT)
        tick = Line(P(1, y_lo) + 0.12 * DOWN, P(1, y_lo) + 0.12 * UP, color=GREY_B, stroke_width=4)
        curve = VMobject(stroke_color=WHITE, stroke_width=5).set_points_smoothly(
            [P(s, np.exp(s)) for s in np.linspace(0, 1, 40)])
        ex_lab = MathTex("y", font_size=MS).next_to(P(0, y_hi), RIGHT, buff=0.15)
        start = Dot(P(0, 1), radius=0.11, color=WHITE)
        eu = Line(P(0, 1), P(1, Y_EU), color=RED, stroke_width=6)
        eud = Dot(P(1, Y_EU), radius=0.12, color=RED)
        eul = Text("Euler", font_size=TS, color=RED).next_to(eud, RIGHT, buff=0.15)
        exd = Dot(P(1, np.e), radius=0.12, color=WHITE)
        txt = ("When the rate changes inside the step, the exact step is no longer exact. Then you need a general "
               "integrator. The simplest one here is Euler's. Take the slope at the start, and walk along it for one step.")
        with self.S(txt, cite="Solà 2017, §4.6.2, pp. 51–52, Eq. (227); Vallado §8.5, p. 528, Eq. (8-5)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), Create(axes_), FadeIn(tl), FadeIn(tick), FadeIn(ex_lab)], rt=1.0)
            self.play(Create(curve), FadeIn(start), FadeIn(exd), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Create(eu), run_time=1.5)
            self.play(FadeIn(eud), FadeIn(eul), run_time=0.8)

        def slope_seg(tt, yy, k, col):
            d = np.array([1.0, k * sy / sx, 0])
            d = d / np.linalg.norm(d) * 0.55
            c = P(tt, yy)
            return Line(c - d, c + d, color=col, stroke_width=7)
        pts = [(0.0, 1.0), (0.5, 1.5), (0.5, 1.75), (1.0, 2.75)]
        segs = VGroup(*[slope_seg(tt, yy, k, VEC) for (tt, yy), k in zip(pts, K_RK)])
        dots = VGroup(*[Dot(P(tt, yy), radius=0.09, color=VEC) for tt, yy in pts])
        klabs = VGroup(*[MathTex(f"k_{i + 1}", font_size=MS, color=VEC) for i in range(4)])
        klabs[0].next_to(P(0, 1), UL, buff=0.15)
        klabs[1].next_to(P(0.5, 1.5), DOWN, buff=0.3).shift(0.25 * RIGHT)
        klabs[2].next_to(P(0.5, 1.75), UL, buff=0.15)
        klabs[3].next_to(P(1.0, 2.75), LEFT, buff=0.45).shift(0.2 * UP)
        rkd = Dot(P(1, Y_RK), radius=0.12, color=GREEN)
        rkl = Text("RK4", font_size=TS, color=GREEN).next_to(rkd, RIGHT, buff=0.15).shift(0.12 * DOWN)
        eqs = VGroup(
            MathTex(r"k_1 = f(t,\ \mathbf x)", font_size=MS),
            MathTex(r"k_2 = f(t+\tfrac h2,\ \mathbf x+\tfrac h2 k_1)", font_size=MS),
            MathTex(r"k_3 = f(t+\tfrac h2,\ \mathbf x+\tfrac h2 k_2)", font_size=MS),
            MathTex(r"k_4 = f(t+h,\ \mathbf x+h\,k_3)", font_size=MS),
            MathTex(r"\mathbf x_{+} = \mathbf x + \tfrac h6\,(k_1+2k_2+2k_3+k_4)", font_size=MS, color=GREEN),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        if eqs.width > CX1 - (-0.2) - 0.1:
            eqs.scale_to_fit_width(CX1 - (-0.2) - 0.1)
        eqs.move_to([0, 0.0, 0]).align_to([-0.2, 0, 0], LEFT)
        txt = ("The classic fourth order Runge Kutta method does better. It samples the slope four times. Once at the "
               "start, twice in the middle, and once at the end. Then it walks along a weighted average, with "
               "weights one, two, two and one, over six.")
        with self.S(txt, cite="Vallado §8.5, pp. 528–529, Eq. (8-6)") as t:
            T = self.sent_times(t, txt)
            self.play(eu.animate.set_opacity(0.35), eud.animate.set_opacity(0.35), eul.animate.set_opacity(0.35),
                      run_time=0.8)
            self.at(t, T[2][0])
            self.play(Create(segs[0]), FadeIn(dots[0]), FadeIn(klabs[0]), FadeIn(eqs[0]), run_time=1.0)
            self.play(Create(segs[1]), FadeIn(dots[1]), FadeIn(klabs[1]), FadeIn(eqs[1]),
                      Create(segs[2]), FadeIn(dots[2]), FadeIn(klabs[2]), FadeIn(eqs[2]), run_time=1.4)
            self.play(Create(segs[3]), FadeIn(dots[3]), FadeIn(klabs[3]), FadeIn(eqs[3]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(eqs[4]), FadeIn(rkd), FadeIn(rkl), run_time=1.5)

        res = VGroup(MathTex(r"\text{exact: } e = 2.72", font_size=MS),
                     MathTex(rf"\text{{Euler: }} {Y_EU:.2f}", font_size=MS, color=RED),
                     MathTex(rf"\text{{RK4: }} {Y_RK:.2f}", font_size=MS, color=GREEN)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to([3.4, 0.3, 0])
        assert f"{np.e:.2f}" == "2.72"
        prob = MathTex(r"\dot y = y,\ \ y(0) = 1,\ \ h = 1", font_size=MS).move_to([3.4, 2.1, 0])
        txt = ("Let's compute it for the case where the rate of y equals y, starting at one, with one step of length one. The exact answer is two "
               "point seven two. Euler gives two. Runge Kutta gives two point seven one.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(prob)], keep=[h, axes_, tl, tick, ex_lab, curve, start, exd, eu, eud, eul, segs, dots,
                                            klabs, rkd, rkl], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(res[0]), Indicate(exd, color=WHITE, scale_factor=1.6), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(res[1]), eu.animate.set_opacity(1), eud.animate.set_opacity(1),
                      eul.animate.set_opacity(1), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(res[2]), Indicate(rkd, color=GREEN, scale_factor=1.6), run_time=1.2)

        order = VGroup(Text("4th order:", font_size=TX, color=GREEN),
                       MathTex(r"\text{global error} \sim h^4", font_size=MS, color=GREEN)).arrange(DOWN, buff=0.2)
        order.move_to([3.4, -2.3, 0])
        txt = ("This method is of fourth order. Its global error is of fourth order in the step size. You will "
               "measure that yourself in the notebook.")
        with self.S(txt, cite="Vallado §8.5, p. 529") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(order), run_time=1.3)
            self.at(t, T[2][0])
            self.play(Indicate(order, color=GREEN, scale_factor=1.06), run_time=1.3)

        # norm drift of plain RK4 on q
        PX0, PX1, PY0, PY1 = -4.4, 5.6, -2.3, 1.4
        nmax = 8e-4

        def Pp(t, y):
            return np.array([PX0 + (PX1 - PX0) * t / T4, PY0 + (PY1 - PY0) * y / nmax, 0])
        pax = VGroup(Line(Pp(0, 0), Pp(T4 * 1.03, 0), color=GREY_B, stroke_width=4),
                     Line(Pp(0, 0), Pp(0, nmax), color=GREY_B, stroke_width=4))
        plab = VGroup(MathTex(r"\|\mathbf q\| - 1", font_size=MS).next_to(Pp(0, nmax), RIGHT, buff=0.5),
                      MathTex("0", font_size=MS).next_to(Pp(0, 0), LEFT, buff=0.15),
                      MathTex(r"60\ \mathrm s", font_size=MS).next_to(Pp(T4, 0), DOWN, buff=0.15),
                      MathTex(r"8\times10^{-4}", font_size=MS).next_to(Pp(0, nmax), LEFT, buff=0.15))
        tg = np.arange(len(NORM4)) * DT4
        drift = VMobject(stroke_color=RED, stroke_width=6).set_points_as_corners([Pp(a, b) for a, b in zip(tg, NORM4)])
        setup = Tex(r"$\boldsymbol\omega(t)$ varies,\ \ $h = 0.5$ s,\ \ plain RK4", font_size=MS).move_to([0, 2.3, 0])
        qq = Text("norm stays 1?", font_size=TX, color=VEC).move_to([0.6, 1.0, 0])
        with self.S("Now apply it to the quaternion, with q dot as the slope. Does Runge Kutta keep the norm at exactly one?", tone="question") as t:
            self.swap([FadeIn(pax), FadeIn(plab), FadeIn(setup), FadeIn(qq)], keep=[h], rt=1.2)
        self.wait(PAUSE)

        endv = MathTex(rf"\|\mathbf q\| = {1 + NORM4[-1]:.4f}", font_size=MT, color=RED).move_to([0.6, 1.0, 0])
        txt = ("Let's check. Here the rate varies, and the run lasts sixty seconds, with steps of half a second. "
               "The norm ends at one point zero zero zero seven. Close, but not one.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(Create(drift), run_time=max(2.0, T[1][0] - (self.renderer.time - t.start)))
            self.at(t, T[1][0])
            self.play(FadeOut(qq), FadeIn(endv), run_time=1.2)

        flat = VMobject(stroke_color=GREEN, stroke_width=7).set_points_as_corners(
            [Pp(a, b) for a, b in zip(tg, NORM4N)])
        nz = MathTex(r"\mathbf q \leftarrow \mathbf q/\|\mathbf q\|", font_size=MT, color=GREEN).move_to([-1.5, -0.4, 0])
        txt = ("So check the norm over time, and normalize q after each step. Divide q by its length. Markley and "
               "Crassidis also normalize the estimates of one of their filters, for numerical precision.")
        with self.S(txt, cite="Solà 2017, §4.6.2, p. 52; M&C §5.8, p. 222") as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(drift, color=RED, scale_factor=1.0), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(nz), Create(flat), run_time=1.8)

        keyf = Tex(r"varying $\boldsymbol\omega$: RK4 on $\dot{\mathbf q}$, then normalize", font_size=MT, color=VEC)
        keyf.move_to([0, 2.3, 0])
        with self.S("When the rate varies, take a Runge Kutta step on q dot, and then normalize.",
                    cite="Vallado §8.5, p. 529, Eq. (8-6); Solà 2017, p. 52", tone="key") as t:
            self.swap([FadeIn(keyf)], keep=[h, pax, plab, drift, flat, endv, nz], rt=1.0)
            self.seq(t, [(Circumscribe(keyf, color=VEC, stroke_width=5, buff=0.15), 2.0)])

    # ==================================================================
    # 5 · Coning: a preview
    # ==================================================================
    def ch_coning(self):
        h = self.heading("5 · Coning: a preview")
        # two orders of the same two turns
        bx1 = (CX0, -0.3, -1.6, CY1)
        bx2 = (0.3, CX1, -1.6, CY1)
        v1 = self.axis_view(bx1, [_AB], pad=0.35)
        v2 = self.axis_view(bx2, [_BA], pad=0.35)
        f1 = VGroup(frame3(v1, lambda: np.eye(3), [None] * 3, [GREY_D] * 3, sw=5, live=False),
                    frame3(v1, lambda: _AB, [None] * 3, [C1, C2, C3], sw=7, live=False))
        f2 = VGroup(frame3(v2, lambda: np.eye(3), [None] * 3, [GREY_D] * 3, sw=5, live=False),
                    frame3(v2, lambda: _BA, [None] * 3, [C1, C2, C3], sw=7, live=False))
        c1 = MathTex(r"90^\circ\ \text{about } 1,\ \text{then about } 2", font_size=MS).move_to([LX, -2.3, 0])
        c2 = MathTex(r"90^\circ\ \text{about } 2,\ \text{then about } 1", font_size=MS).move_to([RX, -2.3, 0])
        for c in (c1, c2):
            if c.width > 6.0:
                c.scale_to_fit_width(6.0)
        txt = ("One last trap. Rotations do not commute, in general. Turn about one axis and then another, and you usually end up "
               "somewhere else than in the reverse order.")
        with self.S(txt, cite="M&C §2.1, p. 18; §2.7, p. 38") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h)], rt=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(f1), FadeIn(c1), run_time=1.2)
            self.play(FadeIn(f2), FadeIn(c2), run_time=1.2)

        # coning
        s = ValueTracker(0.0)                                     # simulated time
        v = self.axis_view((CX0, -0.6, -2.9, CY1), [cone_A(tt) for tt in np.linspace(0, CT, 20)], pad=0.35)
        Nf = frame3(v, lambda: np.eye(3), [None] * 3, [GREY_D] * 3, sw=5)
        Bf = frame3(v, lambda: cone_A(s.get_value()), [r"\mathbf b_1", r"\mathbf b_2", None],
                    [C1, C2, C3], sw=6)
        # b3 label pinned left of the cone trace (trace spans x -5.03..-3.73, y 1.26..1.97)
        Bf.add(MathTex(r"\mathbf b_3", font_size=MS, color=C3).move_to([-5.5, 1.62, 0]))

        def b3trace():
            tt = s.get_value()
            if tt < 0.1:
                return VMobject()
            ts = np.linspace(0, tt, max(3, int(80 * tt / CT) + 3))
            return VMobject(stroke_color=C3, stroke_width=5, stroke_opacity=0.8, fill_opacity=0).set_points_smoothly(
                [v.p(cone_A(x)[2]) for x in ts])
        tr = always_redraw(b3trace)
        wc = np.array([3.6, -0.2, 0])
        Rw = 1.4
        wax = VGroup(Line(wc + (Rw + 0.4) * LEFT, wc + (Rw + 0.4) * RIGHT, color=GREY_B, stroke_width=4),
                     Line(wc + (Rw + 0.4) * DOWN, wc + (Rw + 0.4) * UP, color=GREY_B, stroke_width=4))
        wl = VGroup(MathTex(r"\omega_1", font_size=MS, color=C1).next_to(wax[0].get_end(), DOWN, buff=0.12),
                    MathTex(r"\omega_2", font_size=MS, color=C2).next_to(wax[1].get_end(), RIGHT, buff=0.15))
        wcirc = DashedVMobject(Circle(Rw, color=GREY_B, stroke_width=4).move_to(wc), num_dashes=40)
        warr = always_redraw(lambda: arrow2(wc, wc + Rw * np.array([np.cos(CW * s.get_value()),
                                                                    np.sin(CW * s.get_value()), 0]), VEC, 7, 0.26))
        wtl = MathTex(r"\boldsymbol\omega \text{ in } B", font_size=MS, color=VEC).move_to([1.5, 1.7, 0])
        txt = ("Now let two body axes oscillate, ninety degrees out of phase. The rate vector itself turns in a "
               "circle. And the third axis traces a cone. This motion is called coning.")
        with self.S(txt, cite="Blaha & Gilmore 1973, §4.3.5.c, p. 4-20; §5.2.2.a, p. 5-15") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(Nf), FadeIn(Bf), FadeIn(wax), FadeIn(wl), FadeIn(wcirc), FadeIn(warr), FadeIn(wtl)],
                      keep=[h], rt=1.2)
            self.add(tr)
            self.play(s.animate(rate_func=linear).set_value(CT / NCYC * 1.5), run_time=max(3.0, T[2][1] - (self.renderer.time - t.start)))
            self.at(t, T[3][0])
            self.play(Indicate(tr, color=C3, scale_factor=1.0), run_time=1.2)

        avg = VGroup(MathTex(r"\overline{\omega_1} = 0,\ \ \overline{\omega_2} = 0", font_size=MS, color=VEC),
                     Text("net turn?", font_size=TX, color=VEC)).arrange(DOWN, buff=0.25).move_to([3.6, -2.55, 0])
        avg[0].move_to([3.6, -2.6, 0])
        avg[1].move_to([3.6, 2.35, 0])
        txt = "Over each cycle, every rate component averages to zero. So does the body end where it started?"
        with self.S(txt, tone="question") as t:
            self.seq(t, [(FadeIn(avg[0]), 1.0), (FadeIn(avg[1]), 0.8)])
        self.wait(PAUSE)

        res = MathTex(rf"4\ \text{{cycles: }} {CONE_DEG}^\circ", font_size=MT, color=RED).move_to([3.6, 2.35, 0])
        txt = ("Let's compute it with tiny exact steps. After four cycles, the body has turned about forty four "
               "degrees, mostly about its third axis. Adding up each axis on its own would give zero.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(s.animate(rate_func=linear).set_value(CT), run_time=max(3.0, T[1][0] - (self.renderer.time - t.start)))
            self.at(t, T[1][0])
            self.play(FadeOut(avg[1]), FadeIn(res), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Indicate(avg[0], color=VEC, scale_factor=1.08), run_time=1.3)

        comp = VGroup(Text("Draper algorithm:", font_size=TS, color=WHITE),
                      Text("compensates coning", font_size=TS, color=GREEN),
                      Text("error grows with f · Δt", font_size=TS, color=RED)).arrange(DOWN, buff=0.15)
        comp.move_to([3.6, -0.2, 0])
        txt = ("In the Draper report, the attitude algorithm compensates for this drift. The error that "
               "remains grows with the frequency of the motion, times the step size.")
        with self.S(txt, cite="Blaha & Gilmore 1973, §3.2.3, p. 3-11; §5.2.2.a, pp. 5-15, 5-21; Fig. 4.3.8, p. 4-21") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(comp[0]), FadeIn(comp[1])], keep=[h, Nf, Bf, tr, res, avg[0]], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(comp[2]), run_time=1.2)
            keyf = Text("rate vector turns → order of small turns matters", font_size=TX, color=VEC)
            if keyf.width > CX1 - CX0 - 0.3:
                keyf.scale_to_fit_width(CX1 - CX0 - 0.3)
            keyf.move_to([0, -2.65, 0])
            with self.key_after(t, "When the rate vector turns, the order of the small turns matters. That is "
                                   "coning, and the Draper algorithm compensates for it.",
                                cite="M&C §2.7, p. 38; Blaha & Gilmore 1973, p. 3-11, p. 5-15") as t2:
                self.swap([FadeIn(keyf)], keep=[h, Nf, Bf, tr, res, comp], rt=1.0)
                self.seq(t2, [(Circumscribe(keyf, color=VEC, stroke_width=5, buff=0.15), 2.0)])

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
            if mob.width > cw - 0.15:
                mob.scale_to_fit_width(cw - 0.15)
            return mob.move_to([x0 + cw / 2, y0 + 0.45, 0])
        # 1: rates in
        g = MathTex(r"\dot A = -[\boldsymbol\omega\times]A", font_size=MS, color=VEC).move_to(mid(0))
        out.append(VGroup(g, cap(0, Text("ω in B", font_size=TS))))
        # 2: circle + tangent
        c = mid(1) + 0.15 * UP
        r = (ch - 1.2) / 2 - 0.12
        a = -PI / 6
        p = c + r * np.array([np.cos(a), np.sin(a), 0])
        g = VGroup(Circle(r, color=GREY_B, stroke_width=4).move_to(c), Line(c, p, color=WHITE, stroke_width=5),
                   Dot(p, radius=0.1, color=WHITE),
                   arrow2(p, p + 0.8 * np.array([-np.sin(a), np.cos(a), 0]), VEC, 6, 0.2))
        out.append(VGroup(g, cap(1, MathTex(r"\dot{\mathbf q} = \frac{1}{2}[\boldsymbol\omega;0]\otimes\mathbf q",
                                            font_size=MS))))
        # 3: exact step
        g = MathTex(r"\mathbf q_+ = \delta\mathbf q\otimes\mathbf q", font_size=MS, color=VEC).move_to(mid(2))
        out.append(VGroup(g, cap(2, Text("constant rate: exact", font_size=TS))))
        # 4: RK4 + normalise
        g = MathTex(r"\mathbf q \leftarrow \mathbf q/\|\mathbf q\|", font_size=MS, color=GREEN).move_to(mid(3))
        out.append(VGroup(g, cap(3, Text("RK4, then normalize", font_size=TS))))
        # 5: coning
        c = mid(4)
        g = VGroup(Ellipse(width=2.0, height=0.6, color=C3, stroke_width=5).move_to(c + 0.55 * UP),
                   Line(c + 0.75 * DOWN, c + 0.55 * UP + 1.0 * LEFT, color=GREY_B, stroke_width=4),
                   Line(c + 0.75 * DOWN, c + 0.55 * UP + 1.0 * RIGHT, color=GREY_B, stroke_width=4))
        out.append(VGroup(g, cap(4, Text("coning", font_size=TS))))
        return out

    def ch_recap(self):
        h = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(h)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("Body rates drive the attitude. q dot is one half of omega times q, and it keeps the norm. For a "
               "constant rate, one exact step does the job. For a varying rate, use Runge Kutta, then normalize. And when "
               "the rate vector turns, the order of small turns matters.")
        with self.S(txt, cite="M&C §3.1.1, §3.2.1, pp. 68–71; §6.2.2, p. 251; Vallado §8.5, p. 529; "
                              "Blaha & Gilmore 1973, p. 5-15", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][0], color=VEC, scale_factor=1.1), run_time=0.9)
            for k in range(1, 5):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=VEC),
                     Text("four functions  ·  D6  ·  gnclab check m01.L4", font_size=TX, color=GREY_B),
                     Text("then: gnclab drill m01.L4  ·  gnclab next", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.45).move_to(center_of(CBOX))
        with self.S("Next, open the lesson notebook. Write the four functions, and run the lesson check. Derive D "
                    "six on paper, and run the drill. After that, the module project and the exam are waiting.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
