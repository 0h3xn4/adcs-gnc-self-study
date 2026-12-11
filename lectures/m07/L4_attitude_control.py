"""m07.L4 - Attitude control (animated lecture).

Built on the approved M01 lectures and the later ones (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M07):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy from the same values the narration uses
  (asserted below): the error quaternion of a 10 deg error, the large-slew simulation and its
  energy (M&C Eq. 7.9), the 300 deg unwinding runs, the chattering count, the size of the
  gyroscopic term, the turn of the torque direction under per-axis clipping;
- after every animation a layout check reports content outside the grid, text below the
  phone minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m07.py, lesson m07 L4): the lecture does not show or say the
natural frequency, the damping ratio or the gains of the small-error loop (derivation D6, drills
m07.attitude-pd); it says only that the spring acts on half the angle and names D6. It shows no
time derivative of the Lyapunov function (lesson exercise), no numeric PD torque for a given
quaternion (drill), no numeric hysteresis update for given h, delta, dq4 values (drill), no
numeric gyroscopic term omega x J omega (drill) and no numeric saturated torque vector (drill;
the saturation picture shows directions only). It names D6, the notebook and
"gnclab check m07.L4" instead. The simulation gains (kp = 2, kd = 6) are not shown.

Course conventions (lesson m07 L4, M&C): scalar-last quaternion, dq = q (x) q_ref^-1
(M&C Eq. 7.2 with q_c -> q_ref), dq = [dq_v; dq4], tau for M&C's L, J w' = -w x (J w) + tau.
Su & Zhang (arXiv:2206.15077) write q = (eta, eps) with the scalar first; converted.
Every cited narration block is listed in L4_attitude_control.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np

from gnclab.lecture_anim import (BG, GAP, QUESTION_PAUSE, SENTENCE_PAUSE, TONES, LectureScene, agenda,
                                 course_map)

# ----------------------------------------------------------------------------
# layout grid (scene units; frame 14.22 x 8)
# ----------------------------------------------------------------------------
HEAD_Y0, HEAD_Y1 = 3.0, 3.75
CX0, CX1, CY0, CY1 = -6.6, 6.6, -3.1, 2.8
CBOX = (CX0, CX1, CY0, CY1)


def center_of(box):
    return np.array([(box[0] + box[1]) / 2, (box[2] + box[3]) / 2, 0.0])


# colours (one meaning each, the whole lecture)
BODY = "#58c4dd"                  # the body, its attitude (the course's BLUE accent)
TGT = GREEN                       # the target attitude; the good variant
ERR = YELLOW                      # error quaternion, highlights
CRIT = RED                        # the bad variant (unwinding, chattering, clipping)
DMP = ORANGE                      # rate / damper
RC = GREY_B                       # axes, limits

MT = 48
MS = 44
TX = 32
TS = 30
SW = 6

PAUSE = 1.5                       # prediction pause (intended silence)
QPAUSE = 2.5                      # quick-check pause (intended silence)
D2R = np.pi / 180

# ----------------------------------------------------------------------------
# numbers (numpy only); narration and screen use exactly these
# ----------------------------------------------------------------------------


def qmul(q, p):
    """M&C product (scalar last): q (x) p = [q4 pv + p4 qv - qv x pv; q4 p4 - qv.pv] (M&C Eq. 2.82a)."""
    qv, q4, pv, p4 = q[:3], q[3], p[:3], p[3]
    return np.r_[q4 * pv + p4 * qv - np.cross(qv, pv), q4 * p4 - qv @ pv]


def qinv(q):
    return np.r_[-q[:3], q[3]]


# chapter 1: error quaternion of a 10 deg error about one axis
PHI1 = 10.0
DQV1, DQ41 = np.sin(PHI1 / 2 * D2R), np.cos(PHI1 / 2 * D2R)
HALF1 = PHI1 / 2 * D2R                                            # half the angle, in radians
assert f"{DQV1:.3f}" == "0.087" and f"{DQ41:.3f}" == "0.996" and f"{HALF1:.3f}" == "0.087"
_e = np.array([0.0, 0.0, 1.0])
_q = np.r_[_e * np.sin(PHI1 / 2 * D2R), np.cos(PHI1 / 2 * D2R)]
_dq = qmul(_q, qinv(np.array([0.0, 0.0, 0.0, 1.0])))
assert np.allclose(_dq, _q)                                      # q_ref = identity: dq = q
assert abs(np.cos(90 * D2R)) < 1e-15                             # 180 deg error: dq4 = 0

# chapter 2: large slew, J = diag(10, 12, 8) (lesson notebook inertia), 150 deg about a tilted axis
J = np.diag([10.0, 12.0, 8.0])
JI = np.linalg.inv(J)
KP, KD = 2.0, 6.0                 # simulation gains (not shown on screen)
E2 = np.array([1.0, -2.0, 0.5]) / np.linalg.norm([1.0, -2.0, 0.5])
PHI2 = 150.0
Q20 = np.r_[E2 * np.sin(PHI2 / 2 * D2R), np.cos(PHI2 / 2 * D2R)]


def rigid(x, tau):
    q, w = x[:4], x[4:]
    return np.r_[0.5 * qmul(np.r_[w, 0.0], q), JI @ (-np.cross(w, J @ w) + tau)]


def simulate(q0, w0, T, dt, law):
    """RK4 of the rigid body with the continuous law evaluated in every stage; q normalised."""
    def g(x):
        q = x[:4] / np.linalg.norm(x[:4])
        return rigid(x, law(q, x[4:]))
    x = np.r_[q0, w0]
    out = []
    for k in range(int(round(T / dt)) + 1):
        out.append(np.r_[k * dt, x])
        k1 = g(x)
        k2 = g(x + dt / 2 * k1)
        k3 = g(x + dt / 2 * k2)
        k4 = g(x + dt * k3)
        x = x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        x[:4] /= np.linalg.norm(x[:4])
    return np.array(out)


def pd_plain(q, w):
    dq = qmul(q, qinv(np.array([0.0, 0.0, 0.0, 1.0])))
    return -KP * dq[:3] - KD * w                                 # M&C Eq. (7.7)


T2 = 60.0
SL = simulate(Q20, np.zeros(3), T2, 0.05, pd_plain)
ANG2 = 2 * np.degrees(np.arctan2(np.linalg.norm(SL[:, 1:4], axis=1), np.abs(SL[:, 4])))
W2 = SL[:, 5:8]
V2 = (0.25 * np.einsum("ij,jk,ik->i", W2, J, W2) + 0.5 * KP * np.sum(SL[:, 1:4] ** 2, axis=1)
      + 0.5 * KP * (1 - SL[:, 4]) ** 2)                          # M&C Eq. (7.9)
assert abs(ANG2[0] - 150) < 1e-9 and ANG2[-1] < 0.1             # reaches the target
assert np.max(np.diff(V2)) < 1e-12 and V2[-1] < 1e-3 * V2[0]      # energy never grows
assert np.max(ANG2) <= 150 + 1e-9
TAU0 = np.linalg.norm(pd_plain(SL[0, 1:5], SL[0, 5:8]))           # |tau| at the start (omega = 0)
assert abs(TAU0 - KP * np.sin(75 * D2R)) < 1e-12

# chapter 3: one axis, start at 300 deg; plain law (M&C 7.7) vs signed law (M&C 7.12)
JX = 10.0
TH0 = 300.0


def sim_axis(th0, T, dt, signed):
    def acc(th, w):
        s = np.sign(np.cos(th / 2)) if signed else 1.0
        return (-KP * s * np.sin(th / 2) - KD * w) / JX          # dq_v = sin(th/2), dq4 = cos(th/2)
    th, w = th0, 0.0
    out = []
    for k in range(int(round(T / dt)) + 1):
        out.append((k * dt, th, w))
        a1, b1 = w, acc(th, w)
        a2, b2 = w + dt / 2 * b1, acc(th + dt / 2 * a1, w + dt / 2 * b1)
        a3, b3 = w + dt / 2 * b2, acc(th + dt / 2 * a2, w + dt / 2 * b2)
        a4, b4 = w + dt * b3, acc(th + dt * a3, w + dt * b3)
        th += dt / 6 * (a1 + 2 * a2 + 2 * a3 + a4)
        w += dt / 6 * (b1 + 2 * b2 + 2 * b3 + b4)
    return np.array(out)


T3 = 60.0
UNW = sim_axis(TH0 * D2R, T3, 0.02, False)
SHT = sim_axis(TH0 * D2R, T3, 0.02, True)
UNW_DEG, SHT_DEG = np.degrees(UNW[:, 1]), np.degrees(SHT[:, 1])
assert abs(UNW_DEG[-1]) < 0.5 and UNW_DEG.min() > -0.5           # plain: 300 deg back to 0
assert abs(SHT_DEG[-1] - 360) < 0.5 and SHT_DEG.max() < 360.5    # signed: 60 deg on to 360
assert np.cos(TH0 / 2 * D2R) < 0                                 # dq4 < 0 at 300 deg
# quick check: the signed spring term is the same for dq and -dq
_r = np.random.default_rng(1)
for _ in range(5):
    _d = _r.normal(size=4)
    _d /= np.linalg.norm(_d)
    assert np.allclose(np.sign(-_d[3]) * (-_d[:3]), np.sign(_d[3]) * _d[:3])

# chapter 4: a noisy measurement of dq4 while the body passes slowly through 180 deg
T4, DT4 = 20.0, 0.1
T4S = np.arange(0.0, T4 + 1e-9, DT4)
DQ4_TRUE = np.cos(np.radians(179.0 + 2.0 * T4S / T4) / 2)
DQ4_MEAS = DQ4_TRUE + 0.01 * np.random.default_rng(7).standard_normal(T4S.size)
SGN = np.sign(DQ4_MEAS)
DELTA = 0.05                                                     # hysteresis band (0 < delta < 1)
_h, H4 = 1.0, []
for _d in DQ4_MEAS:
    if _h * _d < -DELTA:                                         # lesson / Su & Zhang III-A
        _h = np.sign(_d)
    H4.append(_h)
H4 = np.array(H4)
FLIPS_SIGN = int(np.sum(np.diff(SGN) != 0))
FLIPS_H = int(np.sum(np.diff(H4) != 0))
assert FLIPS_SIGN == 95 and FLIPS_H == 0
assert DQ4_MEAS.min() > -DELTA and np.abs(DQ4_MEAS).max() < 0.07

# chapter 5: size of the gyroscopic term for a rate about (1,1,1)/sqrt(3); per-axis clipping
U5 = np.ones(3) / np.sqrt(3)
G5 = np.linalg.norm(np.cross(U5, J @ U5))                         # |w x Jw| = |w|^2 G5
TMAX5 = 0.05                                                     # N m (lesson notebook limit)
W_EQ = np.degrees(np.sqrt(TMAX5 / G5))
assert f"{W_EQ:.0f}" == "10"
for _w in (0.01, 0.1, 0.3):
    _wv = _w * U5
    assert abs(_wv @ np.cross(_wv, J @ _wv)) < 1e-15              # the term does no work
    assert abs(np.linalg.norm(np.cross(_wv, J @ _wv)) - G5 * _w ** 2) < 1e-12
TAU_C = np.array([3.0, 1.0])                                     # commanded (units of tau_max / 1.25)
TM = 1.25
TAU_CLIP = np.clip(TAU_C, -TM, TM)
TAU_SCL = TAU_C * TM / np.linalg.norm(TAU_C)
ANG_C = np.degrees(np.arctan2(TAU_C[1], TAU_C[0]))
ANG_CLIP = np.degrees(np.arctan2(TAU_CLIP[1], TAU_CLIP[0]))
ANG_SCL = np.degrees(np.arctan2(TAU_SCL[1], TAU_SCL[0]))
assert f"{ANG_C:.0f}" == "18" and f"{ANG_CLIP:.0f}" == "39" and abs(ANG_SCL - ANG_C) < 1e-12

# ----------------------------------------------------------------------------
# drawing helpers (as in M01-M07)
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
        for x in m.get_family():
            x.audit_ok = True
    return mobs[0] if len(mobs) == 1 else mobs


def polyline(points, color, sw=5, opacity=1.0):
    m = VMobject(stroke_color=color, stroke_width=sw, stroke_opacity=opacity)
    m.set_points_as_corners([np.asarray(p, float) for p in points])
    m.audit_ok = True
    return m


def dashed(a, b, color, sw=4, dash=0.12):
    d = DashedLine(np.asarray(a, float), np.asarray(b, float), color=color, stroke_width=sw, dash_length=dash)
    ok(d)
    return d


def P3(x, y):
    return np.array([x, y, 0.0])


class Plot:
    """A rectangular plot area with a linear or log10 mapping on each axis."""

    def __init__(self, x0, x1, y0, y1, u0, u1, v0, v1, logx=False, logy=False):
        self.box = (x0, x1, y0, y1)
        self.u0, self.u1, self.v0, self.v1 = u0, u1, v0, v1
        self.logx, self.logy = logx, logy

    def X(self, u):
        u = np.log10(u) if self.logx else u
        return self.box[0] + (u - self.u0) / (self.u1 - self.u0) * (self.box[1] - self.box[0])

    def Y(self, v):
        v = np.log10(v) if self.logy else v
        return self.box[2] + (v - self.v0) / (self.v1 - self.v0) * (self.box[3] - self.box[2])

    def p(self, u, v):
        return P3(self.X(u), self.Y(v))

    def curve(self, us, vs, color, sw=6):
        pts = [self.p(u, v) for u, v in zip(us, vs)]
        for q in pts:
            assert self.box[0] - 1e-6 <= q[0] <= self.box[1] + 1e-6 and self.box[2] - 1e-6 <= q[1] <= self.box[3] + 1e-6
        return polyline(pts, color, sw)

    def frame(self, color=GREY_B):
        x0, x1, y0, y1 = self.box
        return VGroup(ok(Line(P3(x0, y0), P3(x1 + 0.25, y0), color=color, stroke_width=4)),
                      ok(Line(P3(x0, y0), P3(x0, y1 + 0.15), color=color, stroke_width=4)))

    def hline(self, v, color=GREY_B, dash=True):
        a, b = P3(self.box[0], self.Y(v)), P3(self.box[1], self.Y(v))
        return dashed(a, b, color) if dash else ok(Line(a, b, color=color, stroke_width=4))

    def vline(self, u, color=GREY_B):
        return dashed(P3(self.X(u), self.box[2]), P3(self.X(u), self.box[3]), color)



def sat_sketch(c, th, s=1.0, color=BODY):
    """A small three-axis spacecraft seen from above: body box and two solar panels, turned by th (rad)."""
    body = Square(side_length=0.62 * s, color=WHITE, stroke_width=4, fill_color="#2a3f5f", fill_opacity=1)
    pl = Rectangle(width=0.62 * s, height=0.3 * s, color=color, stroke_width=4, fill_color="#1d4e6b", fill_opacity=1)
    pr = pl.copy()
    pl.move_to(np.array([0, 0.31 * s + 0.36 * s, 0]))
    pr.move_to(np.array([0, -0.31 * s - 0.36 * s, 0]))
    g = VGroup(pl, pr, body)
    g.rotate(th, about_point=ORIGIN).shift(c)
    ok(g)
    return g


def pointer(c, R, th, color=BODY, r0=0.45):
    a = c + r0 * np.array([np.cos(th), np.sin(th), 0])
    b = c + (R - 0.05) * np.array([np.cos(th), np.sin(th), 0])
    return ok(arrow2(a, b, color, 7, 0.28))


def dial(c, R):
    """Dial: circle, target tick at 0 deg (pointing right)."""
    circ = ok(Circle(radius=R, color=RC, stroke_width=4).move_to(c))
    tick = ok(Line(c + (R - 0.25) * RIGHT, c + (R + 0.25) * RIGHT, color=TGT, stroke_width=8))
    return VGroup(circ, tick)


def arc_path(c, R, a0, a1, color, sw=8):
    """Arc on the dial from angle a0 to a1 (degrees, any direction)."""
    if abs(a1 - a0) < 0.05:
        a1 = a0 + 0.05 * (1 if a1 >= a0 else -1)
    return ok(Arc(radius=R, start_angle=a0 * D2R, angle=(a1 - a0) * D2R, arc_center=c, color=color, stroke_width=sw))


def telescope(c, th, L=2.3, w=0.62):
    tube = Rectangle(width=L, height=w, color=WHITE, stroke_width=4, fill_color="#2a3f5f", fill_opacity=1)
    cap = Rectangle(width=0.22, height=w + 0.16, color=BODY, stroke_width=4, fill_color="#1d4e6b", fill_opacity=1)
    cap.move_to(np.array([L / 2 - 0.05, 0, 0]))
    pan = Rectangle(width=1.0, height=0.22, color=BODY, stroke_width=4, fill_color="#1d4e6b", fill_opacity=1)
    pan.move_to(np.array([-0.2, w / 2 + 0.11, 0]))
    pan2 = pan.copy().move_to(np.array([-0.2, -w / 2 - 0.11, 0]))
    g = VGroup(pan, pan2, tube, cap)
    g.rotate(th, about_point=ORIGIN).shift(c)
    ok(g)
    return g


def star_mark(p, color, r=0.2):
    s = Star(n=5, outer_radius=r, inner_radius=r * 0.45, color=color, stroke_width=4, fill_color=color, fill_opacity=1)
    ok(s)
    return s.move_to(p)


def xmark(q, color, r=0.13, sw=6):
    return ok(VGroup(Line(q + r * UL, q + r * DR, color=color, stroke_width=sw),
                     Line(q + r * UR, q + r * DL, color=color, stroke_width=sw)))


class Lecture(LectureScene):
    lecture_id = "m07.L4"
    title = "Attitude control"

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
        self.ch_error()
        self.ch_pd()
        self.ch_unwind()
        self.ch_hyst()
        self.ch_hardware()
        self.ch_recap()

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 7 · about 8 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.fitw(card, CX1 - CX0 - 0.6)
        self.mark_small(card[0])

        tc = P3(-3.6, -1.9)
        aA, aB = 12.0, 58.0
        sA = star_mark(tc + 4.3 * np.array([np.cos(aA * D2R), np.sin(aA * D2R), 0]), GREY_B, 0.22)
        sB = star_mark(tc + 4.3 * np.array([np.cos(aB * D2R), np.sin(aB * D2R), 0]), TGT, 0.26)
        bg = VGroup(*[ok(Dot(P3(x, y), radius=0.04, color=GREY_B)) for x, y in
                      [(-5.8, 1.9), (-4.4, 2.5), (-0.4, 2.4), (0.4, -2.5), (-6.1, 0.3), (1.0, -1.0)]])
        th = ValueTracker(aA * D2R)
        tel = always_redraw(lambda: telescope(tc, th.get_value()))
        slew = ok(Arc(radius=2.3, start_angle=(aA + 6) * D2R, angle=(aB - aA - 12) * D2R, arc_center=tc,
                      color=ERR, stroke_width=6).add_tip(tip_length=0.22))
        cap1 = Text("a space telescope (sketch)", font_size=TS, color=GREY_B).move_to(P3(3.6, 2.2))
        reg = VGroup(Text("regulation:", font_size=TX, color=WHITE),
                     Text("fixed target attitude", font_size=TX, color=TGT),
                     Text("rate brought to zero", font_size=TX, color=TGT)).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        reg.move_to(P3(3.6, 0.6))
        txt = ("Welcome to Module seven, lesson four. A space telescope such as Hubble must point at a fixed spot in the "
               "sky, and hold still. Markley and Crassidis name it as a case of regulation. You bring the attitude to "
               "a fixed target, and the rate to zero.")
        with self.S(txt, cite="M&C §7.2, p. 289; §7.3, p. 294") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeOut(card), FadeIn(bg), FadeIn(sA), FadeIn(sB), FadeIn(tel), FadeIn(cap1), run_time=1.2)
            self.play(Create(slew), run_time=1.0)
            self.play(th.animate.set_value(aB * D2R), run_time=2.2, rate_func=smooth)
            self.at(t, T[2][0])
            self.play(FadeIn(reg[0]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(reg[1]), run_time=0.8)
            self.play(FadeIn(reg[2]), run_time=0.8)
        tel.clear_updaters()

        hard = VGroup(Text("nonlinear equations", font_size=TX, color=ERR),
                      Text("actuator limits", font_size=TX, color=CRIT)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        hard.move_to(P3(3.6, -1.75))
        txt = ("Large turns are the hard part. The equations are nonlinear, and the actuators have limits. "
               "Today you build a controller that copes with both.")
        with self.S(txt, cite="M&C §7.1, p. 287") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(FadeIn(hard[0]), run_time=0.8)
            self.play(FadeIn(hard[1]), run_time=0.8)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is lesson four of the control module. Lesson three fed back the whole state of a linear model. "
               "Now the plant is a rotating rigid body. Lesson five then splits the job into an inner and an outer loop.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[3], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[2], color=GREY_B, scale_factor=1.08), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[4], color=YELLOW, scale_factor=1.08), run_time=1.5)

        # recap of m07 L3 -------------------------------------------------------
        h_back = band_title("From lesson 3")
        th3 = self.l3_thumbs()
        txt = ("First, a short look back. Feed back the whole state, u equals minus K times x, and the closed loop "
               "poles are the eigenvalues of A minus B times K. The LQR chooses K by trading state error against "
               "input effort. And with an observer, its poles simply join those of the state feedback.")
        with self.S(txt, cite="FBS §7.2, p. 7-15, Thm 7.3; §7.5, p. 7-28, Eqs. (7.29)–(7.30); §8.3, p. 8-13, Thm 8.3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th3[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ write the quaternion PD law and read its gains", font_size=MS),
            Tex(r"2 $\,\cdot\,$ explain unwinding and stop it: sign and hysteresis", font_size=MS),
            Tex(r"3 $\,\cdot\,$ handle the gyroscopic term and torque limits", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, write the quaternion PD law, and know what its gains do. "
               "Second, explain unwinding, and stop it with a sign and with hysteresis. Third, handle the gyroscopic "
               "term and the torque limits.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["The error quaternion", "A spring and a damper", "Unwinding",
                        "Noise at 180°: hysteresis", "Real hardware: gyro term, limits", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l3_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.3)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.2, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.5, 0])
        # 1: u = -Kx moves the poles
        m = mid(0)
        g = VGroup(ok(Line(m + 1.6 * LEFT, m + 1.4 * RIGHT, color=GREY_B, stroke_width=4)),
                   ok(Line(m + 0.8 * RIGHT + 1.3 * DOWN, m + 0.8 * RIGHT + 1.3 * UP, color=GREY_B, stroke_width=4)))
        p0 = m + np.array([1.2, 0, 0])
        p1 = m + np.array([-0.9, 0.0, 0])
        g.add(xmark(p0, CRIT), ok(arrow2(p0 + 0.25 * LEFT, p1 + 0.3 * RIGHT, ERR, 5, 0.2)), xmark(p1, TGT))
        out.append(VGroup(g, cap(0, VGroup(MathTex(r"u=-Kx", font_size=MS), MathTex(r"\lambda(A-BK)", font_size=MS)).arrange(DOWN, buff=0.15))))
        # 2: LQR trade-off: state error versus input effort
        m = mid(1)
        xs = np.linspace(0.35, 2.6, 60)
        o = m + np.array([-1.4, -1.1, 0])
        cur = polyline([o + np.array([x, 0.55 / x, 0]) for x in xs], BODY, 5)
        ax = VGroup(ok(Line(o, o + 2.9 * RIGHT, color=GREY_B, stroke_width=4)), ok(Line(o, o + 2.2 * UP, color=GREY_B, stroke_width=4)))
        g = VGroup(ax, cur, Dot(o + np.array([0.75, 0.55 / 0.75, 0]), radius=0.1, color=ERR))
        out.append(VGroup(g, cap(1, MathTex(r"\int x^TQx + u^TRu", font_size=MS))))
        # 3: separation: two pole sets side by side
        m = mid(2)
        g = VGroup(ok(Line(m + 1.6 * LEFT, m + 1.4 * RIGHT, color=GREY_B, stroke_width=4)),
                   ok(Line(m + 1.0 * RIGHT + 1.3 * DOWN, m + 1.0 * RIGHT + 1.3 * UP, color=GREY_B, stroke_width=4)))
        for p in ((-0.3, 0.6), (-0.3, -0.6)):
            g.add(xmark(m + np.array([p[0], p[1], 0]), BODY))
        for p in ((-1.2, 0.9), (-1.2, -0.9)):
            g.add(xmark(m + np.array([p[0], p[1], 0]), DMP))
        out.append(VGroup(g, cap(2, VGroup(MathTex(r"\lambda(A-BK)", font_size=MS, color=BODY), MathTex(r"\lambda(A-LC)", font_size=MS, color=DMP)).arrange(DOWN, buff=0.15))))
        return out

    # ==================================================================
    # 1 · The error quaternion
    # ==================================================================
    def ch_error(self):
        hd = self.heading("1 · The error quaternion")
        c, R = P3(-3.5, -0.3), 2.0
        dl = dial(c, R)
        phi = ValueTracker(40.0)
        body = always_redraw(lambda: VGroup(sat_sketch(c, phi.get_value() * D2R, 0.9),
                                            pointer(c, R, phi.get_value() * D2R)))
        earc = always_redraw(lambda: arc_path(c, R + 0.32, 0.0, phi.get_value(), ERR, 7))
        phl = always_redraw(lambda: MathTex(r"\varphi", font_size=MT, color=ERR).move_to(
            c + (R + 0.75) * np.array([np.cos(max(phi.get_value(), 16) / 2 * D2R), np.sin(max(phi.get_value(), 16) / 2 * D2R), 0])))
        tl = Text("target", font_size=TS, color=TGT).move_to(c + np.array([R + 0.95, -0.6, 0]))
        ax_l = VGroup(MathTex(r"\mathbf e\ \odot", font_size=MS, color=ERR), Text("axis out of page", font_size=TS, color=GREY_B)
                      ).arrange(RIGHT, buff=0.25).move_to(P3(-3.5, -2.75))
        f1 = MathTex(r"\delta q = q \otimes q_{ref}^{-1}", font_size=MT, color=WHITE).move_to(P3(3.2, 2.0))
        f2 = MathTex(r"\delta q = \begin{bmatrix} \mathbf e\,\sin(\varphi/2) \\ \cos(\varphi/2) \end{bmatrix}",
                     font_size=MT, color=WHITE).move_to(P3(2.9, 0.1))
        lv = MathTex(r"\delta \mathbf q_v", font_size=MS, color=ERR).next_to(f2, RIGHT, buff=0.35).shift(0.42 * UP)
        l4 = MathTex(r"\delta q_4", font_size=MS, color=WHITE).next_to(f2, RIGHT, buff=0.35).shift(0.42 * DOWN)
        txt = ("Your spacecraft points one way, and the target lies another way. The error quaternion tells you how "
               "far to turn, and about which axis. It is q times the inverse of q ref.")
        with self.S(txt, cite="M&C §7.2, p. 289, Eq. (7.2)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(dl), FadeIn(tl), FadeIn(body)], rt=1.2)
            self.at(t, T[1][0])
            self.play(Create(earc), FadeIn(phl), run_time=1.2)
            self.play(FadeIn(ax_l), run_time=0.8)
            self.at(t, T[2][0])
            self.play(Write(f1), run_time=1.5)

        txt = ("Its vector part points along the error axis, and its length is the sine of half the error angle. "
               "Its last part is the cosine of half the angle.")
        with self.S(txt, cite="M&C §2.9.3, p. 45, Eq. (2.124); §7.2, p. 289, Eq. (7.2)") as t:
            T = self.sent_times(t, txt)
            self.play(Write(f2), run_time=1.6)
            self.play(FadeIn(lv), run_time=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(l4), run_time=0.8)

        v1 = VGroup(MathTex(r"\varphi = 10^\circ", font_size=MS, color=ERR),
                    MathTex(rf"|\delta \mathbf q_v| = \sin 5^\circ = {DQV1:.3f}", font_size=MS, color=ERR),
                    MathTex(rf"\delta q_4 = \cos 5^\circ = {DQ41:.3f}", font_size=MS, color=WHITE)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to(P3(2.9, 0.0))
        txt = ("Let's compute it for a ten degree error. Half the angle is five degrees. The vector part has length "
               "zero point zero eight seven, and the last part is zero point nine nine six.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(v1[0]), phi.animate.set_value(PHI1)], keep=[hd, dl, tl, body, earc, phl, ax_l, f1], rt=1.6)
            self.at(t, T[2][0])
            self.play(FadeIn(v1[1]), run_time=0.9)
            self.at(t, T[2][0] + 2.6)
            self.play(FadeIn(v1[2]), run_time=0.9)

        half = MathTex(rf"\varphi/2 = 5^\circ = {HALF1:.3f}\ \mathrm{{rad}}", font_size=MS, color=TGT).move_to(P3(2.9, -1.75))
        apx = MathTex(r"\delta \mathbf q_v \approx \delta\boldsymbol\vartheta/2", font_size=MT, color=TGT).move_to(P3(2.9, -2.6))
        txt = ("Now take half the angle, five degrees, in radians. That is zero point zero eight seven as well. "
               "For small errors, the vector part is half the error angle.")
        with self.S(txt, cite="M&C §6.2.1.1, p. 241, Eq. (6.16)", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(FadeIn(half), run_time=1.0)
            self.play(Indicate(VGroup(v1[1], half), color=TGT, scale_factor=1.06), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Write(apx), run_time=1.4)

        q = MathTex(r"\varphi = 180^\circ:\ \ \delta q_4 = \ ?", font_size=MT, color=ERR).move_to(P3(2.9, 0.0))
        with self.S("Time for a quick check. The error grows to one hundred eighty degrees. What is the last part now?",
                    tone="question") as t:
            self.swap([FadeIn(q), phi.animate.set_value(180.0)], keep=[hd, dl, tl, body, earc, phl, ax_l, f1], rt=1.8)
        self.wait(QPAUSE)

        ans = MathTex(r"\delta q_4 = \cos 90^\circ = 0", font_size=MT, color=ERR).move_to(P3(2.9, -1.0))
        txt = ("Zero. Half of one hundred eighty is ninety degrees, and its cosine is zero. Keep this point in mind "
               "for chapter four.")
        with self.S(txt, cite="M&C §2.9.3, p. 45, Eq. (2.124)") as t:
            self.play(FadeIn(ans), run_time=1.0)
            self.play(Indicate(ans, color=ERR, scale_factor=1.1), run_time=1.2)

        key = VGroup(Text("vector part: the axis", font_size=TS, color=ERR),
                     Text("last part: 1 → 0 at 180°", font_size=TS, color=WHITE)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to(P3(2.9, -2.3))
        self.fitw(key, 6.4)
        txt = ("The vector part points along the axis of the turn. The last part is one at the target, and falls to "
               "zero at one hundred eighty degrees.")
        with self.S(txt, cite="M&C §2.9.3, p. 45, Eq. (2.124)", tone="key") as t:
            self.play(FadeIn(key), run_time=1.0)
        body.clear_updaters()
        earc.clear_updaters()
        phl.clear_updaters()

    # ==================================================================
    # 2 · A spring and a damper
    # ==================================================================
    def ch_pd(self):
        hd = self.heading("2 · A spring and a damper")
        eul = MathTex(r"J\dot{\boldsymbol\omega} = -\boldsymbol\omega\times(J\boldsymbol\omega) + \boldsymbol\tau",
                      font_size=MT, color=WHITE).move_to(P3(0, 2.2))
        c, R = P3(-3.6, -0.9), 1.75
        dl = dial(c, R)
        th = 55.0
        body = VGroup(sat_sketch(c, th * D2R, 0.85), pointer(c, R, th * D2R))
        txt = ("Your plant is the rigid body from Module two. A torque changes the rate, through Euler's equation. "
               "And the rate turns the attitude, as in Module one.")
        with self.S(txt, cite="M&C §7.2, p. 289, Eq. (7.1)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(dl), FadeIn(body)], rt=1.0)
            self.at(t, T[1][0])
            self.play(Write(eul), run_time=1.6)
            self.at(t, T[2][0])
            self.play(Indicate(body, color=BODY, scale_factor=1.08), run_time=1.2)

        law = MathTex(r"\boldsymbol\tau = ", r"-k_p\,\delta\mathbf q_v", r" - k_d\,\boldsymbol\omega", font_size=MT)
        law[1].set_color(ERR)
        law[2].set_color(DMP)
        law.move_to(P3(2.6, 0.5))
        sp = Text("spring", font_size=TS, color=ERR).move_to(P3(law[1].get_center()[0] - 0.3, law.get_bottom()[1] - 0.45))
        dp = Text("damper", font_size=TS, color=DMP).move_to(P3(law[2].get_center()[0] + 0.35, law.get_bottom()[1] - 0.45))
        gp = MathTex(r"k_p,\ k_d > 0", font_size=MS, color=GREY_B).move_to(P3(2.6, -1.6))
        tq = ok(Arc(radius=R + 0.35, start_angle=(th - 6) * D2R, angle=-34 * D2R, arc_center=c, color=ERR,
                    stroke_width=7).add_tip(tip_length=0.24))
        wq = ok(Arc(radius=R - 0.45, start_angle=(th + 4) * D2R, angle=26 * D2R, arc_center=c, color=DMP,
                    stroke_width=6).add_tip(tip_length=0.2))
        wl = MathTex(r"\boldsymbol\omega", font_size=MS, color=DMP).move_to(c + (R - 0.95) * np.array([np.cos(78 * D2R), np.sin(78 * D2R), 0]) + 0.1 * LEFT)
        txt = ("Here is the law. Push back toward the target, like a spring. And slow the rate down, like a damper. The "
               "torque is minus k p times the vector part, minus k d times omega. Both gains are positive.")
        with self.S(txt, cite="M&C §7.2, p. 290, Eq. (7.7)") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(Create(tq), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Create(wq), FadeIn(wl), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Write(law), run_time=1.6)
            self.play(FadeIn(sp), FadeIn(dp), run_time=0.8)
            self.at(t, T[4][0])
            self.play(FadeIn(gp), run_time=0.8)

        # one axis, small errors: mass, spring, damper
        wall = ok(Line(P3(-5.6, -1.6), P3(-5.6, 0.6), color=GREY_B, stroke_width=8))
        zz = [P3(-5.6, -0.15)]
        for i in range(1, 9):
            zz.append(P3(-5.6 + 0.3 * i, -0.15 + (0.3 if i % 2 else -0.3)))
        zz.append(P3(-2.6, -0.15))
        spring = polyline(zz, ERR, 6)
        mass = VGroup(ok(Square(side_length=1.3, color=WHITE, stroke_width=5, fill_color="#2a3f5f", fill_opacity=1)
                         .move_to(P3(-1.95, -0.5))), MathTex("J", font_size=MT, color=WHITE).move_to(P3(-1.95, -0.5)))
        damp = VGroup(ok(Line(P3(-5.6, -1.05), P3(-4.3, -1.05), color=DMP, stroke_width=6)),
                      ok(Line(P3(-4.3, -1.35), P3(-4.3, -0.75), color=DMP, stroke_width=6)),
                      ok(polyline([P3(-4.6, -1.45), P3(-3.6, -1.45), P3(-3.6, -0.65), P3(-4.6, -0.65)], DMP, 6)),
                      ok(Line(P3(-3.6, -1.05), P3(-2.6, -1.05), color=DMP, stroke_width=6)))
        xa = ok(arrow2(P3(-2.6, -1.95), P3(-1.0, -1.95), WHITE, 5, 0.2))
        xl = MathTex(r"\delta\vartheta", font_size=MS, color=WHITE).next_to(xa, DOWN, buff=0.12)
        half = MathTex(r"\delta q_v \approx \delta\vartheta/2", font_size=60, color=ERR).move_to(P3(3.0, 0.2))
        hl = Text("spring on half the angle", font_size=TS, color=ERR).move_to(P3(3.0, -0.75))
        self.fitw(hl, 6.6)
        d6 = Text("damping ratio: derivation D6", font_size=TS, color=GREY_B).move_to(P3(3.0, -2.2))
        self.fitw(d6, 6.6)
        txt = ("On one axis, with small errors, this is the classic mass, spring and damper. But here is the trap. The "
               "spring pulls on the vector part, and that is only half the angle. Keep the one half when you choose "
               "the gains. Derivation D six asks you for the damping ratio.")
        with self.S(txt, cite="M&C §12.2.1.1, pp. 438–439, Eqs. (12.55)–(12.58); §6.2.1.1, p. 241, Eq. (6.16)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(wall), FadeIn(spring), FadeIn(mass), FadeIn(damp), FadeIn(xa), FadeIn(xl)], keep=[hd, eul], rt=1.2)
            self.at(t, T[2][0])
            self.play(Write(half), run_time=1.4)
            self.play(FadeIn(hl), run_time=0.8)
            self.at(t, T[4][0])
            self.play(FadeIn(d6), run_time=0.8)

        q = MathTex(r"\varphi_0 = 150^\circ\ ?", font_size=60, color=ERR).move_to(P3(0, 0.0))
        with self.S("Before I show it. Does this law still work for a large error, say one hundred fifty degrees?",
                    tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        pa = Plot(-5.4, -0.9, -1.6, 1.6, 0, T2, 0, 160)
        pv = Plot(1.0, 5.5, -1.6, 1.6, 0, T2, 0, V2[0] * 1.07)
        idx = np.r_[np.arange(0, len(SL), 4), len(SL) - 1]
        ca = pa.curve(SL[idx, 0], ANG2[idx], ERR, 7)
        cv = pv.curve(SL[idx, 0], V2[idx], TGT, 7)
        fa = VGroup(pa.frame(), pv.frame())
        la = Text("error angle", font_size=TS, color=ERR).move_to(P3(-3.15, 2.2))
        lv = Text("energy V", font_size=TS, color=TGT).move_to(P3(3.25, 2.2))
        t150 = MathTex(r"150^\circ", font_size=MS, color=GREY_B).next_to(P3(pa.box[0], pa.Y(150)), LEFT, buff=0.12)
        tt = VGroup(MathTex("t", font_size=MS, color=GREY_B).move_to(P3(pa.box[1] + 0.05, pa.box[2] - 0.45)),
                    MathTex("t", font_size=MS, color=GREY_B).move_to(P3(pv.box[1] + 0.05, pv.box[2] - 0.45)),
                    MathTex(rf"{T2:.0f}\ \mathrm{{s}}", font_size=MS, color=GREY_B).move_to(P3(pa.box[1] - 0.75, pa.box[2] - 0.45)))
        cap = Text("computed: J = diag(10, 12, 8), 150° about a tilted axis", font_size=TS, color=GREY_B).move_to(P3(0, -2.8))
        self.fitw(cap, 12.6)
        txt = ("Yes. Here is a simulation, with a turn about a tilted axis. The book proves it with an energy "
               "function. Kinetic energy plus a spring energy can never grow. So the body comes to rest at the "
               "target, from any starting attitude.")
        with self.S(txt, cite="M&C §7.2, pp. 290–291, Eqs. (7.7)–(7.11)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(fa), FadeIn(la), FadeIn(t150), FadeIn(tt), FadeIn(cap)], keep=[hd], rt=1.0)
            self.play(Create(ca), run_time=2.0)
            self.at(t, T[1][0])
            self.play(FadeIn(lv), run_time=0.6)
            self.play(Create(cv), run_time=2.0)
            self.at(t, T[3][0])
            self.play(Indicate(cv, color=TGT, scale_factor=1.04), run_time=1.2)

        txt = ("In plain words, picture a ball that rolls in a bowl, with friction. The spring energy is its height, "
               "and the kinetic energy is its speed. The damper only takes energy away, so the ball settles at the "
               "bottom.")
        with self.S(txt, cite="M&C §7.2, p. 290, Eqs. (7.9)–(7.11)", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.at(t, T[1][0])
            self.play(Indicate(lv, color=TGT, scale_factor=1.15), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Indicate(cv, color=TGT, scale_factor=1.04), run_time=1.2)

        tq = MathTex(rf"|\boldsymbol\tau(0)| \approx {TAU0:.1f}\ \mathrm{{N\,m}}", font_size=MS, color=CRIT).move_to(P3(-2.75, 0.95))
        txt = ("Now look at the torque this asked for. At the start, it is about one point nine newton meters. That "
               "is almost forty times the torque limit of the small satellite in chapter five.")
        assert f"{TAU0:.1f}" == "1.9" and 37 < TAU0 / TMAX5 < 40
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(FadeIn(tq), run_time=0.9)
            self.at(t, T[2][0])
            self.play(Indicate(tq, color=CRIT, scale_factor=1.1), run_time=1.2)

        key = Text("spring on the error, damper on the rate", font_size=TX, color=WHITE).move_to(P3(0, 2.45))
        self.fitw(key, 12.0)
        txt = "The PD law is a spring on the error and a damper on the rate. And its energy never grows."
        with self.S(txt, cite="M&C §7.2, p. 290, Eqs. (7.7), (7.9)–(7.11)", tone="key") as t:
            self.play(FadeOut(la), FadeOut(lv), FadeIn(key), run_time=1.0)

    # ==================================================================
    # 3 · Unwinding
    # ==================================================================
    def half_circle_fig(self, c, R):
        ax = VGroup(ok(Line(c + (R + 0.45) * LEFT, c + (R + 0.45) * RIGHT, color=GREY_B, stroke_width=4)),
                    ok(Line(c + 0.3 * DOWN, c + (R + 0.4) * UP, color=GREY_B, stroke_width=4)))
        circ = ok(Arc(radius=R, start_angle=0, angle=PI, arc_center=c, color=WHITE, stroke_width=4))
        l4 = MathTex(r"\delta q_4", font_size=MS, color=GREY_B).move_to(c + np.array([R + 0.6, 0.45, 0]))
        lv = MathTex(r"\delta q_v", font_size=MS, color=GREY_B).move_to(c + np.array([0.6, R + 0.35, 0]))
        sp = Dot(c + R * RIGHT, radius=0.13, color=TGT)
        sd = ok(Circle(radius=0.15, color=CRIT, stroke_width=6).move_to(c + R * LEFT))
        p1 = MathTex("+1", font_size=MS, color=TGT).move_to(c + np.array([R - 0.05, -0.55, 0]))
        m1 = MathTex("-1", font_size=MS, color=CRIT).move_to(c + np.array([-R + 0.05, -0.55, 0]))
        return VGroup(ax, circ, l4, lv), VGroup(sp, p1), VGroup(sd, m1)

    def ch_unwind(self):
        hd = self.heading("3 · Unwinding")
        c, R = P3(-3.5, -0.4), 1.85
        hc, hR = P3(3.3, -0.9), 1.9
        dl = dial(c, R)
        shade = ok(Sector(radius=R, start_angle=PI, angle=PI, arc_center=c, stroke_width=0, fill_color=CRIT, fill_opacity=0.15))
        shl = MathTex(r"\delta q_4 < 0", font_size=MS, color=CRIT).move_to(P3(c[0] - 2.2, c[1] - R - 0.55))
        th = ValueTracker(TH0)
        body = always_redraw(lambda: VGroup(sat_sketch(c, th.get_value() * D2R, 0.8),
                                            pointer(c, R, th.get_value() * D2R)))
        same = MathTex(r"A(-q) = A(q)", font_size=MT, color=WHITE).move_to(P3(3.3, 1.9))
        l300 = MathTex(r"300^\circ", font_size=MS, color=BODY).move_to(c + (R + 0.95) * np.array([np.cos(308 * D2R), np.sin(308 * D2R), 0]))
        txt = ("Now a trap. q and minus q describe the same attitude. One full turn changes the sign of q, but not "
               "the attitude.")
        with self.S(txt, cite="M&C §2.9.3, p. 47") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(dl), FadeIn(body), FadeIn(l300)], rt=1.0)
            self.at(t, T[1][0])
            self.play(Write(same), run_time=1.4)

        with self.S("Start at three hundred degrees on one axis. Which way should the body turn?", tone="question") as t:
            self.play(FadeIn(shade), FadeIn(shl), run_time=1.0)
        self.wait(PAUSE)

        hax, hst, hsd = self.half_circle_fig(hc, hR)
        hcap = Text("half-angle circle", font_size=TS, color=GREY_B).move_to(P3(3.3, 1.9))
        pt = ValueTracker(TH0)
        hdot = always_redraw(lambda: Dot(hc + hR * np.array([np.cos(pt.get_value() / 2 * D2R), np.sin(pt.get_value() / 2 * D2R), 0]),
                                         radius=0.14, color=BODY))
        trailA = always_redraw(lambda: arc_path(c, R + 0.3, TH0, th.get_value(), CRIT, 8))
        htrA = always_redraw(lambda: arc_path(hc, hR, TH0 / 2, pt.get_value() / 2, CRIT, 9))
        lA = Text("300° back", font_size=TS, color=CRIT).move_to(P3(-3.5, 2.3))
        sv = ValueTracker(0.0)
        tA = UNW[:, 0]
        txt = ("The short way is sixty degrees forward, to three hundred sixty, which is the same attitude as zero. But the "
               "law without the sign turns the body three hundred degrees back. That is five times farther. This is "
               "called unwinding.")
        with self.S(txt, cite="M&C §7.2, p. 291; Su & Zhang, arXiv:2206.15077, §III-A, p. 8") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hax), FadeIn(hst), FadeIn(hsd), FadeIn(hcap), FadeIn(hdot)],
                      keep=[hd, dl, body, l300, shade, shl], rt=1.0)
            self.add(trailA, htrA)
            self.at(t, T[1][0])
            th.add_updater(lambda m: m.set_value(np.interp(sv.get_value(), tA, UNW_DEG)))
            pt.add_updater(lambda m: m.set_value(np.interp(sv.get_value(), tA, UNW_DEG)))
            self.add(th, pt)
            self.play(sv.animate.set_value(40.0), run_time=4.5, rate_func=linear)
            th.clear_updaters()
            pt.clear_updaters()
            self.remove(th, pt)
            self.play(FadeIn(lA), run_time=0.8)
        trailA.clear_updaters()
        htrA.clear_updaters()

        sad = VGroup(Text("law without the sign:", font_size=TS, color=WHITE),
                     Text("+1 stable, −1 a saddle", font_size=TS, color=CRIT)).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        sad.move_to(P3(3.3, 2.15))
        txt = ("At three hundred degrees, the last part of the error is negative. On the half-angle circle, the law "
               "without the sign treats minus one as a separate balance point. That point is unstable, so the body runs away from it, the "
               "long way round.")
        with self.S(txt, cite="Su & Zhang, arXiv:2206.15077, §III-A, p. 8; M&C §7.2, p. 291") as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(shl, color=CRIT, scale_factor=1.15), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeOut(hcap), FadeIn(sad), run_time=0.9)
            self.at(t, T[2][0])
            self.play(Indicate(hsd, color=CRIT, scale_factor=1.4), run_time=1.2)

        # signed law: reset to 300 deg, take the short way
        law = MathTex(r"\boldsymbol\tau = -k_p\,\mathrm{sign}(\delta q_4)\,\delta\mathbf q_v - k_d\,\boldsymbol\omega",
                      font_size=MS, color=TGT)
        self.fitw(law, 12.4)
        law.move_to(P3(0, 2.3))
        trailB = always_redraw(lambda: arc_path(c, R + 0.3, TH0, th.get_value(), TGT, 8))
        htrB = always_redraw(lambda: arc_path(hc, hR, TH0 / 2, pt.get_value() / 2, TGT, 9))
        lB = Text("60° on", font_size=TS, color=TGT).move_to(P3(-0.95, -1.85))
        sv2 = ValueTracker(0.0)
        txt = ("You fix it with one sign. Multiply the spring term by the sign of delta q four. When it is negative, the "
               "push turns around, and the body takes the sixty degree path.")
        with self.S(txt, cite="M&C §7.2, p. 291, Eq. (7.12)") as t:
            T = self.sent_times(t, txt)
            th.set_value(TH0)
            pt.set_value(TH0)
            hsd_g = VGroup(ok(Circle(radius=0.15, color=TGT, stroke_width=6).move_to(hc + hR * LEFT)),
                           VGroup(MathTex("-1", font_size=MS, color=TGT), Text(": same attitude", font_size=TS, color=TGT)
                                  ).arrange(RIGHT, buff=0.08).move_to(hc + np.array([-hR + 1.25, -0.6, 0])))
            self.swap([FadeIn(law), Transform(hsd, hsd_g)], keep=[hd, dl, body, l300, shade, shl, hax, hst, hsd, hdot], rt=1.4)
            trailB.update()
            htrB.update()
            self.add(trailB, htrB)
            self.at(t, T[2][0])
            th.add_updater(lambda m: m.set_value(np.interp(sv2.get_value(), SHT[:, 0], SHT_DEG)))
            pt.add_updater(lambda m: m.set_value(np.interp(sv2.get_value(), SHT[:, 0], SHT_DEG)))
            self.add(th, pt)
            self.play(sv2.animate.set_value(40.0), run_time=3.5, rate_func=linear)
            th.clear_updaters()
            pt.clear_updaters()
            self.remove(th, pt)
            self.play(FadeIn(lB), run_time=0.8)
        trailB.clear_updaters()
        htrB.clear_updaters()
        body.clear_updaters()
        hdot.clear_updaters()

        q = MathTex(r"\delta q \to -\delta q\ ?", font_size=MT, color=ERR).move_to(P3(-3.3, 0.0))
        with self.S("Time for a quick check. Your software flips the sign of q. Does the law with the sign change its torque?",
                    tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd, law, hax, hst, hsd], rt=1.0)
        self.wait(QPAUSE)

        alg = MathTex(r"\mathrm{sign}(-\delta q_4)\,(-\delta\mathbf q_v) = \mathrm{sign}(\delta q_4)\,\delta\mathbf q_v",
                      font_size=MS, color=TGT)
        self.fitw(alg, 12.4)
        alg.move_to(P3(0, -2.6))
        txt = ("No. The sign and the vector part both flip, so the torque stays the same. With the sign, the law sees one "
               "attitude, not two.")
        with self.S(txt, cite="M&C §7.2, p. 291, Eq. (7.12)", tone="key") as t:
            self.play(FadeIn(alg), run_time=1.2)
            self.play(Indicate(VGroup(hst, hsd), color=TGT, scale_factor=1.2), run_time=1.2)

    # ==================================================================
    # 4 · Noise at 180 degrees: hysteresis
    # ==================================================================
    def ch_hyst(self):
        hd = self.heading("4 · Noise at 180°: hysteresis")
        x0, x1 = -4.9, 3.5
        py = Plot(x0, x1, 0.75, 2.3, 0, T4, -0.075, 0.075)
        ps = Plot(x0, x1, -0.95, 0.15, 0, T4, -1.3, 1.3)
        ph = Plot(x0, x1, -2.85, -1.75, 0, T4, -1.3, 1.3)
        zero = py.hline(0.0, GREY_B)
        cy = py.curve(T4S, DQ4_MEAS, BODY, 4)
        st_pts = []
        for k in range(len(T4S)):
            if k > 0 and SGN[k] != SGN[k - 1]:
                st_pts.append(ps.p(T4S[k], SGN[k - 1]))
            st_pts.append(ps.p(T4S[k], SGN[k]))
        cs = polyline(st_pts, CRIT, 4)
        hpts = [ph.p(T4S[0], H4[0]), ph.p(T4S[-1], H4[-1])]
        assert np.all(H4 == 1.0)
        chh = polyline(hpts, TGT, 7)
        ly = MathTex(r"\delta q_4", font_size=MS, color=BODY).move_to(P3(-5.85, py.Y(0.0)))
        ls = Text("sign", font_size=TS, color=CRIT).move_to(P3(-5.75, ps.Y(0.0)))
        lh = VGroup(MathTex("h", font_size=MS, color=TGT).move_to(P3(-5.75, ph.Y(0.0))),
                    MathTex("+1", font_size=MS, color=GREY_B).move_to(P3(x1 + 0.4, ph.Y(1.0))))
        sp = VGroup(MathTex("+1", font_size=MS, color=GREY_B).move_to(P3(x1 + 0.4, ps.Y(1.0))),
                    MathTex("-1", font_size=MS, color=GREY_B).move_to(P3(x1 + 0.4, ps.Y(-1.0))))
        fr = VGroup(ok(Line(P3(x0, py.box[2]), P3(x0, py.box[3]), color=GREY_B, stroke_width=4)), zero,
                    ok(Line(P3(x0, ps.Y(0)), P3(x1, ps.Y(0)), color=GREY_B, stroke_width=4)))
        meas = Text("measured near 180°", font_size=TS, color=GREY_B)
        meas.move_to(P3(-0.7, 2.6))
        txt = ("The sign has a price. At exactly one hundred eighty degrees, delta q four is zero, and the sign jumps. "
               "With sensor noise there, the torque can switch back and forth. That is called chattering.")
        with self.S(txt, cite="Su & Zhang, arXiv:2206.15077, §III-A, p. 9; M&C §7.2, p. 291") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(fr), FadeIn(ly), FadeIn(meas)], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(cy), run_time=2.0)
            self.at(t, T[2][0])
            self.play(FadeIn(ls), FadeIn(sp), Create(cs), run_time=2.2)
            self.at(t, T[3][0])
            self.play(Indicate(cs, color=CRIT, scale_factor=1.03), run_time=1.2)

        txt = ("Markley and Crassidis note that an error of exactly one hundred eighty degrees is no concern in "
               "practice. The trouble is noise near it.")
        with self.S(txt, cite="M&C §7.2, p. 291; Su & Zhang, arXiv:2206.15077, §III-A, p. 9") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(Indicate(cy, color=BODY, scale_factor=1.03), run_time=1.2)

        why = VGroup(Text("continuous law: always a second equilibrium", font_size=TS, color=WHITE),
                     Text("simple switch: small noise can fool it", font_size=TS, color=CRIT)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to(P3(-0.7, -2.3))
        self.fitw(why, 11.0)
        txt = ("This is not a tuning problem. No law that is continuous in the attitude can pull every starting attitude to the target. There is always a second balance point. And a simple "
               "switch cannot be both global and robust to small noise.")
        with self.S(txt, cite="Su & Zhang, arXiv:2206.15077, §I, p. 2") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(FadeIn(why[0]), run_time=0.9)
            self.at(t, T[3][0])
            self.play(FadeIn(why[1]), run_time=0.9)

        rule = MathTex(r"h^+ = \begin{cases} h & h\,\delta q_4 \ge -\delta \\ \mathrm{sign}(\delta q_4) & \text{otherwise} \end{cases}",
                       font_size=MS, color=TGT)
        rule.move_to(P3(-0.7, -2.15))
        band = VGroup(py.hline(DELTA, TGT), py.hline(-DELTA, TGT))
        bl = MathTex(r"\pm\delta", font_size=MS, color=TGT).move_to(P3(x1 + 0.55, py.Y(-DELTA)))
        txt = ("You fix it with memory. Keep a variable h, plus one or minus one, and use it in place of the sign. Switch h "
               "only when h times delta q four falls below minus delta. Delta is a band between zero and one.")
        with self.S(txt, cite="Su & Zhang, arXiv:2206.15077, §III-A, p. 9") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(rule)], keep=[hd, fr, ly, meas, cy, ls, sp, cs], rt=1.2)
            self.at(t, T[2][0])
            self.play(Indicate(rule, color=TGT, scale_factor=1.05), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Create(band), FadeIn(bl), run_time=1.2)

        qq = MathTex(r"\delta = 0.05:\ \ h\ \text{flips}\ ?", font_size=MS, color=TGT).move_to(P3(-0.7, -2.3))
        with self.S("Before I show it. With a band of zero point zero five, how often does h flip here?",
                    tone="question") as t:
            self.swap([FadeIn(qq)], keep=[hd, fr, ly, meas, cy, ls, sp, cs, band, bl], rt=1.0)
        self.wait(PAUSE)

        hfr = ok(Line(P3(x0, ph.Y(0)), P3(x1, ph.Y(0)), color=GREY_B, stroke_width=4))
        n1 = Text(f"{FLIPS_SIGN} flips", font_size=TS, color=CRIT).move_to(P3(x1 + 1.85, ps.Y(0.0)))
        n2 = Text(f"{FLIPS_H} flips", font_size=TS, color=TGT).move_to(P3(x1 + 1.85, ph.Y(0.0)))
        txt = ("Not once. Let's count. The simple sign flips ninety five times in twenty seconds. h stays at plus one, "
               "so the torque keeps one direction.")
        assert FLIPS_SIGN == 95
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hfr), FadeIn(lh)], keep=[hd, fr, ly, meas, cy, ls, sp, cs, band, bl], rt=1.0)
            self.play(Create(chh), run_time=1.4)
            self.at(t, T[2][0])
            self.play(FadeIn(n1), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(n2), run_time=0.8)

        txt = ("In plain words, h remembers which way the body was told to turn. It changes its mind only when delta "
               "q four is clearly past the band.")
        with self.S(txt, cite="Su & Zhang, arXiv:2206.15077, §III-A, p. 9") as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(chh, color=TGT, scale_factor=1.05), run_time=1.2)
            self.at(t, T[1][0])
            self.play(Indicate(band, color=TGT, scale_factor=1.03), run_time=1.2)

        txt = ("This fix has a small price, a detour. Inside the band, the body may take the longer way by a little. The width "
               "delta trades that against robustness to noise.")
        with self.S(txt, cite="Su & Zhang, arXiv:2206.15077, §I, p. 2; §III-B, p. 9", tone="key") as t:
            self.play(Indicate(band, color=TGT, scale_factor=1.03), run_time=1.4)

    # ==================================================================
    # 5 · Real hardware: gyroscopic term and torque limits
    # ==================================================================
    def ch_hardware(self):
        hd = self.heading("5 · Real hardware: gyro term, limits")
        o = P3(-3.9, -1.2)
        w = o + np.array([2.6, 0.9, 0])
        jw = o + np.array([1.4, 2.4, 0])
        aw = ok(arrow2(o, w, WHITE, 7, 0.26))
        ajw = ok(arrow2(o, jw, BODY, 7, 0.26))
        lw = MathTex(r"\boldsymbol\omega", font_size=MT, color=WHITE).move_to(w + np.array([0.35, -0.3, 0]))
        ljw = MathTex(r"J\boldsymbol\omega", font_size=MT, color=BODY).move_to(jw + np.array([0.0, 0.4, 0]))
        cr = VGroup(ok(Circle(radius=0.22, color=ERR, stroke_width=6).move_to(o)), Dot(o, radius=0.08, color=ERR))
        lcr = MathTex(r"\boldsymbol\omega\times J\boldsymbol\omega", font_size=MS, color=ERR).move_to(o + np.array([0.1, -0.75, 0]))
        lcr2 = Text("out of the page", font_size=TS, color=ERR).move_to(o + np.array([0.1, -1.35, 0]))
        eul = MathTex(r"J\dot{\boldsymbol\omega} = ", r"-\boldsymbol\omega\times(J\boldsymbol\omega)", r" + \boldsymbol\tau",
                      font_size=MT).move_to(P3(2.6, 1.9))
        eul[1].set_color(ERR)
        nw = MathTex(r"\boldsymbol\omega^T(\boldsymbol\omega\times J\boldsymbol\omega) = 0", font_size=MT, color=ERR).move_to(P3(2.6, 0.4))
        nwl = Text("no work, no energy", font_size=TS, color=GREY_B).move_to(P3(2.6, -0.5))
        self.fitw(nwl, 6.6)
        txt = ("Euler's equation has one more term, omega cross J omega. It couples one axis to the others. It is always at right "
               "angles to omega, so it does no work. That is why it drops out of the energy, and the PD law converges "
               "without it.")
        with self.S(txt, cite="M&C §7.2, pp. 289–290, Eqs. (7.1b), (7.8)–(7.11)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), Write(eul)], rt=1.2)
            self.at(t, T[1][0])
            self.play(Indicate(eul[1], color=ERR, scale_factor=1.08), run_time=1.2)
            self.at(t, T[2][0])
            self.play(GrowArrow(aw), FadeIn(lw), run_time=0.9)
            self.play(GrowArrow(ajw), FadeIn(ljw), run_time=0.9)
            self.play(FadeIn(cr), FadeIn(lcr), FadeIn(lcr2), run_time=0.9)
            self.at(t, T[3][0])
            self.play(Write(nw), run_time=1.2)
            self.play(FadeIn(nwl), run_time=0.8)

        pg = Plot(-5.4, -0.9, -2.0, 1.7, 0, 15, 0, 0.12)
        ws = np.linspace(0, 15, 121)
        cg = pg.curve(ws, G5 * (ws * D2R) ** 2, ERR, 7)
        lim = pg.hline(TMAX5, CRIT)
        mk = Dot(pg.p(W_EQ, TMAX5), radius=0.12, color=WHITE)
        vl = dashed(pg.p(W_EQ, 0), pg.p(W_EQ, TMAX5), GREY_B)
        ticks = VGroup()
        for v in (0, 5, 10, 15):
            ticks.add(MathTex(str(v), font_size=MS, color=GREY_B).move_to(P3(pg.X(v), pg.box[2] - 0.42)))
        xl = Text("rate, deg/s", font_size=TS, color=GREY_B).move_to(P3(-3.15, -2.84))
        yl = MathTex(r"|\boldsymbol\omega\times J\boldsymbol\omega|", font_size=MS, color=ERR).move_to(P3(-3.6, 2.35))
        ll = MathTex(r"0.05\ \mathrm{N\,m}", font_size=MS, color=CRIT).move_to(P3(-4.35, pg.Y(TMAX5) + 0.4))
        cap = VGroup(Text("J = diag(10, 12, 8)", font_size=TS, color=GREY_B), Text("rate about (1, 1, 1)", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.12).move_to(P3(2.6, -2.45))
        self.fitw(cap, 6.6)
        txt = ("But it grows with the square of the rate. Let's compute it for the small satellite of the lesson. "
               "Near ten degrees per second, it is already as large as a torque limit of zero point zero five newton "
               "meters.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(pg.frame()), FadeIn(ticks), FadeIn(xl), FadeIn(yl), FadeIn(cap)], keep=[hd, eul], rt=1.0)
            self.play(Create(cg), run_time=1.6)
            self.at(t, T[2][0])
            self.play(Create(lim), FadeIn(ll), run_time=1.0)
            self.play(Create(vl), FadeIn(mk, scale=0.5), run_time=1.0)

        law = MathTex(r"\boldsymbol\tau = ", r"\boldsymbol\omega\times(J\boldsymbol\omega)", r" - k_p\, s\,\delta\mathbf q_v - k_d\boldsymbol\omega",
                      font_size=MS)
        law[1].set_color(ERR)
        self.fitw(law, 6.6)
        law.move_to(P3(2.6, 0.5))
        sl = MathTex(r"s = \mathrm{sign}(\delta q_4)\ \text{or}\ h", font_size=MS, color=GREY_B).move_to(P3(2.6, -0.45))
        jl = Text("only as good as your J", font_size=TS, color=CRIT).move_to(P3(2.6, -1.4))
        txt = ("So the book's exercises add this term to the law, which cancels it. The cancellation is only as good "
               "as your inertia matrix.")
        with self.S(txt, cite="lesson L4 form; M&C Problems 7.1–7.2, pp. 337–338 (gains × J); §7.3, p. 294") as t:
            T = self.sent_times(t, txt)
            self.play(Write(law), run_time=1.6)
            self.play(FadeIn(sl), run_time=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(jl), run_time=0.8)

        # saturation: torque plane
        k = 0.8
        tc = P3(-3.6, -0.6)
        axs = VGroup(ok(Line(tc + 2.9 * LEFT, tc + 2.9 * RIGHT, color=GREY_B, stroke_width=4)),
                     ok(Line(tc + 2.0 * DOWN, tc + 2.6 * UP, color=GREY_B, stroke_width=4)))
        box = ok(Square(side_length=2 * TM * k, color=CRIT, stroke_width=5).move_to(tc))
        circ = ok(Circle(radius=TM * k, color=TGT, stroke_width=5).move_to(tc))
        vc = ok(arrow2(tc, tc + k * np.r_[TAU_C, 0], ERR, 7, 0.26))
        vk = ok(arrow2(tc, tc + k * np.r_[TAU_CLIP, 0], CRIT, 7, 0.26))
        vs = ok(arrow2(tc, tc + k * np.r_[TAU_SCL, 0], TGT, 8, 0.24))
        lc = Text("asked", font_size=TS, color=ERR).move_to(tc + k * np.r_[TAU_C, 0] + np.array([-0.2, 0.45, 0]))
        t1 = MathTex(r"\tau_1", font_size=MS, color=GREY_B).move_to(tc + np.array([2.6, -0.4, 0]))
        t2 = MathTex(r"\tau_2", font_size=MS, color=GREY_B).move_to(tc + np.array([0.45, 2.35, 0]))
        r1 = VGroup(Text("clip each axis:", font_size=TS, color=CRIT),
                    MathTex(rf"{ANG_C:.0f}^\circ \to {ANG_CLIP:.0f}^\circ", font_size=MS, color=CRIT)).arrange(RIGHT, buff=0.25)
        r2 = VGroup(Text("scale the vector:", font_size=TS, color=TGT),
                    MathTex(rf"{ANG_C:.0f}^\circ \to {ANG_SCL:.0f}^\circ", font_size=MS, color=TGT)).arrange(RIGHT, buff=0.25)
        rr = VGroup(r1, r2).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        self.fitw(rr, 5.6)
        rr.move_to(P3(3.3, 0.6))
        txt = ("Now the limits. A big error with stiff gains asks for more torque than the actuator can give. Clip "
               "each axis, and the direction of the torque turns. Scale the whole vector, and the direction stays.")
        with self.S(txt, cite="M&C §7.1, p. 287") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(axs), FadeIn(t1), FadeIn(t2), FadeIn(box), FadeIn(circ)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(vc), FadeIn(lc), run_time=1.0)
            self.at(t, T[2][0])
            self.play(GrowArrow(vk), FadeIn(r1), run_time=1.2)
            self.at(t, T[3][0])
            self.play(GrowArrow(vs), FadeIn(r2), run_time=1.2)

        q = Text("Energy proof with limits?", font_size=TX, color=ERR).move_to(P3(3.3, -1.3))
        self.fitw(q, 6.0)
        with self.S("Time for a quick check. Does the energy proof still cover a loop with torque limits?",
                    tone="question") as t:
            self.play(FadeIn(q), run_time=1.0)
        self.wait(QPAUSE)

        ans = VGroup(Text("No: it assumes no limits.", font_size=TS, color=CRIT),
                     Text("Test large turns in the", font_size=TS, color=WHITE),
                     Text("notebook simulation.", font_size=TS, color=WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        self.fitw(ans, 6.0)
        ans.move_to(P3(3.3, -2.25))
        txt = ("No. The proof assumes the exact law, without any limits. So the proof cannot vouch for that loop. In "
               "the notebook, you test large turns in a simulation with the real limits.")
        with self.S(txt, cite="M&C §7.2, pp. 290–291, Eqs. (7.7)–(7.11)", tone="key") as t:
            self.play(FadeOut(q), FadeIn(ans), run_time=1.0)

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
        # 1: error quaternion on a dial
        c = mid(0)
        R = 0.85
        g = VGroup(ok(Circle(radius=R, color=RC, stroke_width=4).move_to(c)),
                   ok(Line(c + (R - 0.15) * RIGHT, c + (R + 0.15) * RIGHT, color=TGT, stroke_width=6)),
                   pointer(c, R, 50 * D2R, BODY, 0.1), arc_path(c, R + 0.2, 0, 50, ERR, 5))
        out.append(VGroup(g, cap(0, MathTex(r"\delta q = q\otimes q_{ref}^{-1}", font_size=MS))))
        # 2: energy never grows
        c = mid(1)
        pl = Plot(c[0] - 1.6, c[0] + 1.6, c[1] - 0.8, c[1] + 0.8, 0, T2, 0, V2[0] * 1.05)
        idx = np.r_[np.arange(0, len(SL), 12), len(SL) - 1]
        g = VGroup(pl.frame(), pl.curve(SL[idx, 0], V2[idx], TGT, 5))
        out.append(VGroup(g, cap(1, Text("spring + damper", font_size=TS))))
        # 3: half-angle circle, long and short paths
        c = mid(2) + 0.45 * DOWN
        R = 0.9
        g = VGroup(ok(Arc(radius=R, start_angle=0, angle=PI, arc_center=c, color=WHITE, stroke_width=4)),
                   arc_path(c, R, 150, 0, CRIT, 6), arc_path(c, R, 150, 180, TGT, 7),
                   Dot(c + R * RIGHT, radius=0.08, color=TGT), ok(Circle(radius=0.1, color=TGT, stroke_width=5).move_to(c + R * LEFT)))
        out.append(VGroup(g, cap(2, MathTex(r"\mathrm{sign}(\delta q_4)", font_size=MS))))
        # 4: hysteresis band with flat h
        c = mid(3)
        pl = Plot(c[0] - 1.6, c[0] + 1.6, c[1] - 0.8, c[1] + 0.8, 0, T4, -0.075, 0.075)
        g = VGroup(pl.hline(DELTA, TGT), pl.hline(-DELTA, TGT), pl.curve(T4S, DQ4_MEAS, BODY, 4))
        out.append(VGroup(g, cap(3, Text("hysteresis h", font_size=TS))))
        # 5: torque box and circle
        c = mid(4)
        k = 0.45
        g = VGroup(ok(Square(side_length=2 * TM * k, color=CRIT, stroke_width=4).move_to(c)),
                   ok(Circle(radius=TM * k, color=TGT, stroke_width=4).move_to(c)),
                   ok(arrow2(c, c + k * np.r_[TAU_CLIP, 0], CRIT, 5, 0.16)),
                   ok(arrow2(c, c + k * np.r_[TAU_SCL, 0], TGT, 6, 0.16)))
        out.append(VGroup(g, cap(4, Text("gyro term, limits", font_size=TS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("The error quaternion gives the axis and the size of the turn. The PD law is a spring and a damper, "
               "and its energy never grows. Use the sign of delta q four, so the body does not unwind the long way. "
               "With hysteresis, noise near one hundred eighty degrees cannot flip it. Finally, take care with the gyroscopic "
               "term, and with the torque limits.")
        with self.S(txt, cite="M&C §7.2, pp. 289–291; Su & Zhang §I, §III-A; M&C §7.1, p. 287", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][1], color=ERR, scale_factor=1.1), run_time=0.9)
            for k in range(1, 5):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=ERR),
                     Text("PD torque, hysteresis, saturation, simulation", font_size=TX, color=GREY_B),
                     Text("gnclab check m07.L4  ·  on paper: D6", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        with self.S("Next, open the lesson notebook. Build the PD torque, the hysteresis sign, the saturation and the "
                    "closed loop simulation, and run the lesson check. Test large turns there, with the torque limits. Then derive "
                    "D six on paper.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
