"""m07.L5 - Cascaded loops and allocation (animated lecture).

Built on the approved M01 lectures and M07 L1-L4 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M07):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy from the same values the narration uses
  (asserted below): the rate noise of a differenced attitude, the outer crossover with the inner
  loop as a first-order lag, the attitude step responses for three bandwidth ratios, the
  roll-to-yaw lever ratio of the Lee et al. vehicle, and the yaw-first allocation example;
- after every animation a layout check reports content outside the grid, text below the
  phone minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m07.py, lesson m07 L5): the lecture does not show or say the closed
outer loop T_out, its characteristic polynomial, damping ratio or natural frequency (derivation D8,
drill m07.cascade); the step responses are shown as curves only, without overshoot numbers. It
does not show the mixer matrix, its rows, its inverse or a motor thrust formula (derivation D7,
drill m07.mixer), and it does not give the sign of the yaw torque of a counter-clockwise rotor in
FRD (lesson exercise; D7 depends on it) or say which motors speed up for a yaw torque. The bars of
the allocation example carry no motor numbers. It shows no hover thrust per motor (drill) and no
numeric yaw scale factor from given limits (drill m07.allocation; the example says only "about
half"). It names D7, D8, the notebook and "gnclab check m07.L5" instead.

Course conventions (lesson m07 L5): body FRD (x forward, y right, z down), motors 1..4 at
(+d,+d), (-d,-d), (+d,-d), (-d,+d) with d = l/sqrt(2); 1 and 2 counter-clockwise, 3 and 4
clockwise seen from above; thrust T_i along -z; |tau_z,i| = k_yaw T_i opposite to the spin.
Lee et al. (arXiv:1003.2005) use a "+" layout and call the yaw coefficient c_tau_f.
Every cited narration block is listed in L5_cascade_allocation.sources.md.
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
BODY = "#58c4dd"                  # inner rate loop, the vehicle body, counter-clockwise rotors
OUT = YELLOW                      # outer attitude loop, highlights
TGT = GREEN                       # the good variant, what is kept
CRIT = RED                        # the bad variant, limit violations
DMP = ORANGE                      # clockwise rotors, yaw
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

# chapter 1: rate from a differenced attitude versus the true rate
DT1, SIG1 = 0.005, 0.05                     # 200 Hz, attitude noise 0.05 deg (1 sigma)
T1S = np.arange(0.0, 2.0 + 1e-9, DT1)
TH1 = 5.0 * np.sin(np.pi * T1S)             # deg
W1 = 5.0 * np.pi * np.cos(np.pi * T1S)      # deg/s, true rate
TH1M = TH1 + SIG1 * np.random.default_rng(3).standard_normal(T1S.size)
W1D = np.diff(TH1M) / DT1                   # finite difference
W1M = 0.5 * (W1[1:] + W1[:-1])
NOISE1 = np.std(W1D - W1M)
NOISE1_TH = np.sqrt(2) * SIG1 / DT1
assert f"{NOISE1_TH:.0f}" == "14" and abs(NOISE1 - NOISE1_TH) < 1.5
assert f"{W1.max():.0f}" == "16" and np.abs(W1D).max() < 60

# chapter 2: inner loop as a first-order lag wi/(s + wi); outer gain k
WI2, K2 = 40.0, 4.0


def tin_mag(w, wi):
    return wi / np.sqrt(w ** 2 + wi ** 2)


def lout_mag(w, k, wi):
    return k / w * tin_mag(w, wi)


_lo, _hi = 0.1, 100.0                       # bisection for |L_out| = 1
for _ in range(200):
    _m = np.sqrt(_lo * _hi)
    _lo, _hi = (_m, _hi) if lout_mag(_m, K2, WI2) > 1 else (_lo, _m)
WC2 = _lo
assert f"{WC2:.2f}" == "3.98" and abs(lout_mag(K2, K2, 1e9) - 1) < 1e-9


def outer_step(k, wi, T, dt=1e-3):
    """theta for a unit step of theta_ref: theta' = w, w' = wi (k (1 - theta) - w); RK4."""
    def f(x):
        return np.array([x[1], wi * (k * (1 - x[0]) - x[1])])
    x = np.zeros(2)
    out = []
    for i in range(int(round(T / dt)) + 1):
        out.append((i * dt, x[0]))
        k1 = f(x)
        k2_ = f(x + dt / 2 * k1)
        k3 = f(x + dt / 2 * k2_)
        k4 = f(x + dt * k3)
        x = x + dt / 6 * (k1 + 2 * k2_ + 2 * k3 + k4)
    return np.array(out)


T2 = 3.0
RATIOS = (10, 2, 1)
STEPS = {r: outer_step(K2, r * K2, T2) for r in RATIOS}
OS = {r: STEPS[r][:, 1].max() - 1 for r in RATIOS}
assert OS[10] < 1e-6 and 0.03 < OS[2] < 0.06 and 0.14 < OS[1] < 0.19
assert all(STEPS[r][:, 1].max() < 1.3 and STEPS[r][:, 1].min() > -1e-9 for r in RATIOS)
assert abs(STEPS[10][-1, 1] - 1) < 0.01

# chapter 3/4: yaw authority of the Lee et al. vehicle (arXiv:1003.2005, Sec. VII)
D_LEE, C_LEE = 0.315, 8.004e-3
RATIO4 = D_LEE / C_LEE
assert f"{RATIO4:.0f}" == "39"

# chapter 3: lesson geometry, used only for the hover cancellation check (not shown)
L5, KY5 = 0.125, 0.016
D5 = L5 / np.sqrt(2)
POS5 = np.array([[D5, D5], [-D5, -D5], [D5, -D5], [-D5, D5]])
SPIN5 = np.array([1, 1, -1, -1])                         # +1 counter-clockwise seen from above


def wrench(th, spin_sign=1.0):
    """[T, tau_x, tau_y, tau_z] of four thrusts: tau = sum r_i x (0, 0, -T_i), yaw = k_yaw T_i per spin."""
    tx = np.sum(-POS5[:, 1] * th)
    ty = np.sum(POS5[:, 0] * th)
    tz = spin_sign * KY5 * np.sum(SPIN5 * th)
    return np.array([np.sum(th), tx, ty, tz])


for _sg in (1.0, -1.0):                                  # either yaw sign: equal thrusts give no torque
    assert np.allclose(wrench(np.full(4, 3.0), _sg)[1:], 0)
    for _i in range(3):
        _r = np.r_[POS5[_i], 0.0]
        assert np.allclose(np.cross(_r, [0, 0, -1.0])[:2], [-_r[1], _r[0]])

# chapter 5: allocation example (lesson notebook geometry and limits)
TMIN5, TMAX5 = 0.3, 6.0
M5 = np.array([wrench(e) for e in np.eye(4)]).T          # 4x4 map, built from the model (not shown)
CMD5 = np.array([18.0, 0.15, -0.10, 0.10])
FULL5 = np.linalg.solve(M5, CMD5)
BASE5 = np.linalg.solve(M5, np.r_[CMD5[:3], 0.0])
DYAW5 = np.linalg.solve(M5, np.r_[0.0, 0.0, 0.0, CMD5[3]])
ALPHA5 = min([(TMAX5 - b) / dv for b, dv in zip(BASE5, DYAW5) if dv > 0] +
             [(TMIN5 - b) / dv for b, dv in zip(BASE5, DYAW5) if dv < 0] + [1.0])
GOT5 = BASE5 + ALPHA5 * DYAW5
ACH5 = M5 @ GOT5
assert FULL5.max() > TMAX5 and FULL5.min() > TMIN5            # full command leaves the box
assert BASE5.max() < TMAX5 and BASE5.min() > TMIN5            # without yaw it fits
assert abs(GOT5.max() - TMAX5) < 1e-9 and GOT5.min() >= TMIN5 - 1e-9
assert np.allclose(ACH5[:3], CMD5[:3]) and 0.45 < ACH5[3] / CMD5[3] < 0.55  # "about half"
assert np.allclose(np.linalg.solve(M5, M5 @ FULL5), FULL5)
for _a in np.linspace(ALPHA5, 1.0, 50):                       # sorted bar order never changes while yaw shrinks
    assert list(np.argsort(-(BASE5 + _a * DYAW5))) == list(np.argsort(-FULL5))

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


def xmark(q, color, r=0.13, sw=6):
    return ok(VGroup(Line(q + r * UL, q + r * DR, color=color, stroke_width=sw),
                     Line(q + r * UR, q + r * DL, color=color, stroke_width=sw)))




def block(tex, c, w, h=0.95, color=WHITE, fs=MS):
    r = RoundedRectangle(width=w, height=h, corner_radius=0.12, stroke_color=color, stroke_width=5,
                         fill_color="#13253d", fill_opacity=1).move_to(c)
    m = MathTex(tex, font_size=fs, color=WHITE).move_to(c)
    return VGroup(r, m)


def sumnode(c, color=WHITE, r=0.24):
    c = np.asarray(c, float)
    circ = Circle(radius=r, color=color, stroke_width=5, fill_color=BG, fill_opacity=1).move_to(c)
    plus = VGroup(Line(c + 0.12 * LEFT, c + 0.12 * RIGHT, color=color, stroke_width=4),
                  Line(c + 0.12 * UP, c + 0.12 * DOWN, color=color, stroke_width=4))
    return ok(VGroup(circ, plus))


def wire(points, color, sw=5):
    pts = [np.asarray(p, float) for p in points]
    g = VGroup()
    if len(pts) > 2:
        g.add(polyline(pts[:-1], color, sw))
    g.add(ok(arrow2(pts[-2], pts[-1], color, sw, 0.2)))
    return g


def minus_at(c):
    return MathTex("-", font_size=MS, color=WHITE).move_to(np.asarray(c, float))


def drone_side(c, tilt_deg, s=1.0, thrust=True, tcolor=TGT):
    """Side view: arm bar, hub, two rotors on masts, thrust arrow along the body normal."""
    g = VGroup()
    g.add(Rectangle(width=3.0 * s, height=0.2 * s, color=WHITE, stroke_width=4, fill_color="#2a3f5f", fill_opacity=1))
    g.add(Rectangle(width=0.8 * s, height=0.42 * s, color=WHITE, stroke_width=4, fill_color="#2a3f5f",
                    fill_opacity=1))
    for sx in (-1, 1):
        g.add(Line(np.array([sx * 1.3 * s, 0.1 * s, 0]), np.array([sx * 1.3 * s, 0.38 * s, 0]), color=WHITE,
                   stroke_width=5))
        g.add(Line(np.array([sx * 1.3 * s - 0.5 * s, 0.4 * s, 0]), np.array([sx * 1.3 * s + 0.5 * s, 0.4 * s, 0]),
                   color=BODY, stroke_width=7))
    if thrust:
        g.add(arrow2(np.array([0, 0.25 * s, 0]), np.array([0, 1.75 * s, 0]), tcolor, 7, 0.28))
    g.rotate(tilt_deg * D2R, about_point=ORIGIN).shift(np.asarray(c, float))
    ok(g)
    return g


# top view of the X quad: screen up = body x (forward), screen right = body y (right), z into the page
MOTOR_SCREEN = [(1, 1), (-1, -1), (-1, 1), (1, -1)]       # motors 1..4: (screen x, screen y) signs
MOTOR_CCW = [True, True, False, False]


def spin_arc(p, r, ccw, color):
    a = Arc(radius=r, start_angle=(200 if ccw else -20) * D2R, angle=(220 if ccw else -220) * D2R, arc_center=p,
            color=color, stroke_width=5)
    a.add_tip(tip_length=0.2)
    return ok(a)


def quad_top(c, a=1.25, r=0.52, nums=True, spins=False, sw=8):
    c = np.asarray(c, float)
    g = VGroup()
    arms, rotors, labels, arcs = VGroup(), VGroup(), VGroup(), VGroup()
    for i, (sx, sy) in enumerate(MOTOR_SCREEN):
        p = c + np.array([sx * a, sy * a, 0])
        arms.add(Line(c, p, color=WHITE, stroke_width=sw))
        col = BODY if MOTOR_CCW[i] else DMP
        rotors.add(Circle(radius=r, color=col, stroke_width=5, fill_color="#13253d", fill_opacity=1).move_to(p))
        labels.add(Text(str(i + 1), font_size=TX, color=WHITE, weight="BOLD").move_to(p))
        arcs.add(spin_arc(p, r + 0.18, MOTOR_CCW[i], col))
    hub = Square(side_length=0.5, color=WHITE, stroke_width=5, fill_color="#2a3f5f", fill_opacity=1).move_to(c)
    g.add(arms, hub, rotors)
    if nums:
        g.add(labels)
    ok(arms, hub, rotors)
    g.arms, g.rotors, g.labels, g.arcs = arms, rotors, labels, arcs
    if spins:
        g.add(arcs)
    return g


def motor_pos(c, i, a=1.25):
    sx, sy = MOTOR_SCREEN[i]
    return np.asarray(c, float) + np.array([sx * a, sy * a, 0])


def out_of_page(p, color, r=0.17):
    """The symbol for a vector out of the page (here: thrust up, along -z)."""
    return ok(VGroup(Circle(radius=r, color=color, stroke_width=5).move_to(p), Dot(p, radius=0.06, color=color)))


class Bars:
    """Four motor thrust bars on a linear axis 0..7.5 N, with the motor limits."""

    def __init__(self, x0=-5.5, y0=-2.3, y1=2.15, vmax=7.5, w=0.7, gap=1.15):
        self.x0, self.y0, self.y1, self.vmax, self.w, self.gap = x0, y0, y1, vmax, w, gap

    def Y(self, v):
        return self.y0 + v / self.vmax * (self.y1 - self.y0)

    def xc(self, i):
        return self.x0 + 0.75 + i * self.gap

    def bars(self, vals):
        vals = sorted(vals, reverse=True)          # sorted by size: no motor identity on screen
        g = VGroup()
        for i, v in enumerate(vals):
            vin = min(v, TMAX5)
            b = Rectangle(width=self.w, height=max(0.02, self.Y(vin) - self.y0), stroke_width=0,
                          fill_color=BODY, fill_opacity=1)
            b.move_to([self.xc(i), (self.Y(vin) + self.y0) / 2, 0])
            g.add(b)
            if v > TMAX5 + 1e-9:
                o = Rectangle(width=self.w, height=self.Y(v) - self.Y(TMAX5), stroke_width=0, fill_color=CRIT,
                              fill_opacity=1)
                o.move_to([self.xc(i), (self.Y(v) + self.Y(TMAX5)) / 2, 0])
                g.add(o)
        ok(g)
        return g

    def axes(self):
        x1 = self.xc(3) + 0.75
        base = ok(Line([self.x0, self.y0, 0], [x1, self.y0, 0], color=RC, stroke_width=4))
        top = dashed([self.x0, self.Y(TMAX5), 0], [x1, self.Y(TMAX5), 0], CRIT, 5)
        bot = dashed([self.x0, self.Y(TMIN5), 0], [x1, self.Y(TMIN5), 0], RC, 4)
        ltop = MathTex(r"t_{max} = 6\ \mathrm N", font_size=MS, color=CRIT).next_to(top, RIGHT, buff=0.2)
        lbot = MathTex(r"t_{min} = 0.3\ \mathrm N", font_size=MS, color=RC).next_to(bot, RIGHT, buff=0.2)
        return VGroup(base, top, bot, ltop, lbot)


class Lecture(LectureScene):
    lecture_id = "m07.L5"
    title = "Cascaded loops and allocation"

    # -- checks (as in M01-M07) -------------------------------------------------------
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
        self.ch_two_loops()
        self.ch_bandwidth()
        self.ch_mixer()
        self.ch_yaw()
        self.ch_alloc()
        self.ch_recap()

    # ==================================================================
    # Intro
    # ==================================================================
    def nested_loops(self, c):
        names = [("position", OUT), ("velocity", TGT), ("current", BODY)]
        sizes = [(8.6, 4.2), (6.4, 2.95), (4.2, 1.7)]
        g = VGroup()
        for (n, col), (w, h) in zip(names, sizes):
            r = RoundedRectangle(width=w, height=h, corner_radius=0.25, stroke_color=col, stroke_width=6).move_to(c)
            lab = Text(n + " loop", font_size=TS, color=col)
            lab.move_to(r.get_top() + 0.32 * DOWN)
            g.add(VGroup(ok(r), lab))
        motor = VGroup(ok(Circle(radius=0.38, color=WHITE, stroke_width=5).move_to(c + 0.25 * DOWN)),
                       Text("M", font_size=TS, color=WHITE, weight="BOLD").move_to(c + 0.25 * DOWN))
        g.add(motor)
        return g

    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 7 · about 8 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.fitw(card, CX1 - CX0 - 0.6)
        self.mark_small(card[0])

        nest = self.nested_loops(P3(0, -0.15))
        cap = Text("electrical drive: three nested loops", font_size=TS, color=GREY_B).move_to(P3(0, -2.75))
        txt = ("Welcome to Module seven, lesson five. A typical electrical drive in Feedback Systems runs three loops, "
               "one inside the other. Current is inside, then velocity, then position.")
        with self.S(txt, cite="FBS §1.5, pp. 1-16–1-17, Fig. 1.13") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeOut(card), FadeIn(nest[3]), FadeIn(cap), run_time=1.2)
            self.at(t, T[2][0])
            for k in (2, 1, 0):
                self.play(Create(nest[k][0]), FadeIn(nest[k][1]), run_time=1.0)

        txt = ("The book calls such nested loops common. Today you build two of them for the attitude of a drone. "
               "Then you turn the torque into four motor thrusts.")
        with self.S(txt, cite="FBS §1.5, pp. 1-16–1-17") as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(nest[2][1], color=BODY, scale_factor=1.15), run_time=1.2)
            self.at(t, T[1][0])
            self.play(Indicate(VGroup(nest[1][1], nest[0][1]), color=OUT, scale_factor=1.1), run_time=1.2)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is the last lesson of the control module. Lesson four gave one PD law, from attitude straight "
               "to torque. In Module ten, these loops go into a full six degree of freedom quadrotor model.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[4], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[3], color=GREY_B, scale_factor=1.08), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Indicate(mods[9], color=YELLOW, scale_factor=1.08), run_time=1.5)

        # recap of m07 L4 -------------------------------------------------------
        h_back = band_title("From lesson 4")
        th4 = self.l4_thumbs()
        txt = ("First, a short look back. The PD law is a spring on the error and a damper on the rate. The sign of "
               "delta q four keeps the turn on the shorter path. Torque limits take the loop outside that "
               "proof. Lesson four named one option, a limit on the commanded rate.")
        with self.S(txt, cite="M&C §7.2, pp. 290–291, Eqs. (7.7), (7.12); lesson L4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th4[k], scale=0.9), run_time=1.0)
            self.at(t, T[4][0])
            self.play(Indicate(th4[2][2], color=OUT, scale_factor=1.1), run_time=1.2)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ design a rate loop inside an attitude loop", font_size=MS),
            Tex(r"2 $\,\cdot\,$ build the quadrotor X mixer from its geometry", font_size=MS),
            Tex(r"3 $\,\cdot\,$ allocate under motor limits: yaw gives way first", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, design an inner rate loop and an outer attitude loop, with "
               "enough distance between their speeds. Second, build the quadrotor mixer from its geometry. Third, "
               "share thrust and torque among the motors when they hit their limits.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["Two loops, one inside the other", "Bandwidth separation", "The mixer",
                        "Yaw: the weak axis", "Allocation at the limits", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l4_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.3)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.2, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.55, 0])
        # 1: spring and damper
        m = mid(0)
        wall = ok(Line(m + np.array([-1.7, -1.0, 0]), m + np.array([-1.7, 1.0, 0]), color=GREY_B, stroke_width=7))
        zz = [m + np.array([-1.7, 0.4, 0])]
        for i in range(1, 7):
            zz.append(m + np.array([-1.7 + 0.25 * i, 0.4 + (0.22 if i % 2 else -0.22), 0]))
        zz.append(m + np.array([0.3, 0.4, 0]))
        spring = polyline(zz, OUT, 5)
        damp = VGroup(ok(Line(m + np.array([-1.7, -0.45, 0]), m + np.array([-0.8, -0.45, 0]), color=DMP, stroke_width=5)),
                      ok(polyline([m + np.array([-1.0, -0.75, 0]), m + np.array([-0.2, -0.75, 0]),
                                   m + np.array([-0.2, -0.15, 0]), m + np.array([-1.0, -0.15, 0])], DMP, 5)),
                      ok(Line(m + np.array([-0.2, -0.45, 0]), m + np.array([0.3, -0.45, 0]), color=DMP, stroke_width=5)))
        mass = ok(Square(side_length=1.3, color=WHITE, stroke_width=5, fill_color="#2a3f5f", fill_opacity=1)
                  .move_to(m + np.array([0.95, 0, 0])))
        out.append(VGroup(VGroup(wall, spring, damp, mass),
                          cap(0, MathTex(r"-k_p\,\delta\mathbf q_v - k_d\,\boldsymbol\omega", font_size=MS))))
        # 2: short way on a dial
        m = mid(1)
        R = 1.2
        circ = ok(Circle(radius=R, color=RC, stroke_width=4).move_to(m))
        tick = ok(Line(m + (R - 0.2) * RIGHT, m + (R + 0.2) * RIGHT, color=TGT, stroke_width=8))
        longw = arc_path(m, R + 0.3, 300, 0, CRIT, 6)
        short = ok(Arc(radius=R - 0.3, start_angle=300 * D2R, angle=55 * D2R, arc_center=m, color=TGT,
                       stroke_width=7).add_tip(tip_length=0.2))
        ptr = ok(arrow2(m, m + (R - 0.05) * np.array([np.cos(300 * D2R), np.sin(300 * D2R), 0]), BODY, 6, 0.22))
        out.append(VGroup(VGroup(circ, tick, longw, short, ptr),
                          cap(1, MathTex(r"\mathrm{sign}(\delta q_4)", font_size=MS))))
        # 3: torque limit box, commanded torque outside it
        m = mid(2)
        box = ok(Square(side_length=1.9, color=CRIT, stroke_width=5).move_to(m))
        cmd = ok(arrow2(m, m + np.array([1.55, 0.55, 0]), GREY_B, 5, 0.2))
        lim = Text("rate limit?", font_size=TS, color=OUT)
        out.append(VGroup(VGroup(box, cmd), cap(2, MathTex(r"|\tau_i| \le \tau_{max}", font_size=MS)),
                          lim.move_to([CX0 + cw * 2 + cw / 2, -2.85, 0])))
        return out

    # ==================================================================
    # 1 · Two loops, one inside the other
    # ==================================================================
    def cascade_parts(self, y0=0.9):
        p = {}
        p["ref"] = MathTex(r"\theta_{ref}", font_size=MS, color=WHITE).move_to(P3(-5.95, y0 + 0.55))
        p["a0"] = wire([P3(-6.4, y0), P3(-5.6, y0)], WHITE)
        p["s1"] = sumnode(P3(-5.35, y0), OUT)
        p["a1"] = wire([P3(-5.11, y0), P3(-4.65, y0)], OUT)
        p["k"] = block(r"k_{att}", P3(-4.05, y0), 1.2, color=OUT)
        p["a2"] = wire([P3(-3.45, y0), P3(-2.69, y0)], OUT)
        p["wcmd"] = MathTex(r"\omega_{cmd}", font_size=MS, color=OUT).move_to(P3(-3.05, y0 + 0.78))
        p["s2"] = sumnode(P3(-2.45, y0), BODY)
        p["a3"] = wire([P3(-2.21, y0), P3(-1.75, y0)], BODY)
        p["pi"] = block(r"k_p + \frac{k_i}{s}", P3(-0.65, y0), 2.2, h=1.15, color=BODY)
        p["a4"] = wire([P3(0.45, y0), P3(1.05, y0)], BODY)
        p["tau"] = MathTex(r"\tau", font_size=MS, color=BODY).move_to(P3(0.75, y0 + 0.5))
        p["plant"] = block(r"\frac{1}{Js}", P3(1.8, y0), 1.5, h=1.15, color=WHITE)
        p["a5"] = wire([P3(2.55, y0), P3(3.45, y0)], WHITE)
        p["w"] = MathTex(r"\omega", font_size=MS, color=WHITE).move_to(P3(3.2, y0 + 0.45))
        p["int"] = block(r"\frac{1}{s}", P3(3.9, y0), 0.9, h=1.15, color=WHITE)
        p["a6"] = wire([P3(4.35, y0), P3(5.25, y0)], WHITE)
        p["th"] = MathTex(r"\theta", font_size=MS, color=WHITE).move_to(P3(5.55, y0))
        p["fin"] = wire([P3(3.0, y0), P3(3.0, y0 - 1.1), P3(-2.45, y0 - 1.1), P3(-2.45, y0 - 0.24)], BODY)
        p["gyro"] = Text("gyro", font_size=TS, color=BODY).move_to(P3(0.3, y0 - 1.45))
        p["fout"] = wire([P3(4.85, y0), P3(4.85, y0 - 2.05), P3(-5.35, y0 - 2.05), P3(-5.35, y0 - 0.24)], OUT)
        p["est"] = Text("attitude estimate", font_size=TS, color=OUT).move_to(P3(0.3, y0 - 2.4))
        p["m1"] = minus_at(P3(-5.75, y0 - 0.42))
        p["m2"] = minus_at(P3(-2.85, y0 - 0.42))
        return p

    def ch_two_loops(self):
        hd = self.heading("1 · Two loops, one inside the other")
        dr = ValueTracker(0.0)
        cdr = P3(-3.2, -0.6)
        drone = always_redraw(lambda: drone_side(cdr, dr.get_value(), 1.05))
        gust = ok(arrow2(P3(-1.25, -2.4), P3(-1.25, -1.0), CRIT, 7, 0.28))
        gl = Text("gust", font_size=TS, color=CRIT).move_to(P3(-0.45, -2.1))
        one = VGroup(block(r"\delta q", P3(1.9, 1.4), 1.3, color=WHITE),
                     block(r"\mathrm{PD}", P3(4.0, 1.4), 1.3, color=OUT),
                     block(r"\tau", P3(6.0, 1.4), 1.0, color=WHITE))
        one.add(wire([P3(2.55, 1.4), P3(3.35, 1.4)], WHITE), wire([P3(4.65, 1.4), P3(5.5, 1.4)], OUT))
        onel = Text("lesson 4: one law", font_size=TS, color=GREY_B).move_to(P3(4.0, 0.35))
        txt = ("Picture your drone in a gust. One arm gets pushed up, and the drone starts to tilt. In lesson four, "
               "one PD law went straight from attitude error to torque. Now you split that law in two.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(drone)], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(gust), FadeIn(gl), run_time=0.9)
            self.play(dr.animate.set_value(14.0), run_time=1.6, rate_func=smooth)
            self.at(t, T[2][0])
            self.play(FadeIn(one), FadeIn(onel), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Indicate(one[1], color=OUT, scale_factor=1.15), run_time=1.2)
        drone.clear_updaters()

        p = self.cascade_parts()
        outer = [p[k] for k in ("ref", "a0", "s1", "a1", "k", "a2", "wcmd", "fout", "est", "m1")]
        inner = [p[k] for k in ("s2", "a3", "pi", "a4", "tau", "fin", "gyro", "m2")]
        plant = [p[k] for k in ("plant", "a5", "w", "int", "a6", "th")]
        lo = Text("outer: attitude → rate command", font_size=TS, color=OUT).move_to(P3(0, -2.05))
        li = Text("inner: rate error → torque", font_size=TS, color=BODY).move_to(P3(0, -2.65))
        txt = ("Here is the split. The outer loop compares the attitude with its reference, and turns the error "
               "into a rate command. The inner loop compares that command with the measured rate. It turns the rate "
               "error into a torque.")
        with self.S(txt, cite="FBS §1.5, pp. 1-16–1-17, Fig. 1.13; lesson L5") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(VGroup(*plant))], keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[FadeIn(m) for m in outer], lag_ratio=0.15), run_time=2.0)
            self.play(FadeIn(lo), run_time=0.8)
            self.at(t, T[2][0])
            self.play(LaggedStart(*[FadeIn(m) for m in inner], lag_ratio=0.15), run_time=2.0)
            self.at(t, T[3][0])
            self.play(FadeIn(li), run_time=0.8)

        # why 1: the gyro measures the rate; differencing amplifies noise
        pl = Plot(-5.6, 1.6, -2.3, 1.7, 0, 2.0, -60, 60)
        fr = VGroup(pl.frame(), pl.hline(0))
        idx = np.arange(0, len(W1D))
        noisy = pl.curve(T1S[1:][idx], W1D[idx], CRIT, 4)
        true = pl.curve(T1S, W1, TGT, 7)
        lt = Text("true rate", font_size=TS, color=TGT).move_to(P3(3.9, 1.2))
        ld = Text("differenced attitude", font_size=TS, color=CRIT).move_to(P3(3.9, 0.45))
        yl = Text("rate (°/s)", font_size=TS, color=GREY_B).move_to(P3(-4.6, 2.3))
        tl = MathTex(r"2\ \mathrm s", font_size=MS, color=GREY_B).move_to(P3(pl.box[1], pl.box[2] - 0.45))
        txt = ("Why use two loops? First, a gyro measures the rate directly. You could also difference the attitude, but "
               "that amplifies noise.")
        with self.S(txt, cite="M&C §12.2.1.1, p. 440") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(fr), FadeIn(yl), FadeIn(tl)], keep=[hd], rt=1.0)
            self.play(Create(true), FadeIn(lt), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Create(noisy), FadeIn(ld), run_time=2.0)
            self.bring_to_front(true)
        noise = VGroup(MathTex(r"\sigma_\theta = 0.05^\circ,\ \ 200\ \mathrm{Hz}", font_size=MS, color=WHITE),
                       MathTex(rf"\to\ \sigma_\omega \approx {NOISE1_TH:.0f}^\circ/\mathrm s", font_size=MS, color=CRIT),
                       MathTex(rf"\text{{true peak}}\ {W1.max():.0f}^\circ/\mathrm s", font_size=MS, color=TGT)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to(P3(4.2, -1.3))
        self.fitw(noise, 4.6)
        txt = ("Let's compute it. The attitude has only zero point zero five degrees of noise, sampled two hundred "
               "times a second. The rate from those differences gets about fourteen degrees per second of noise. The "
               "true rate peaks at sixteen.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(FadeIn(noise[0]), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(noise[1]), run_time=0.9)
            self.at(t, T[3][0])
            self.play(FadeIn(noise[2]), run_time=0.9)

        txt = ("In plain words, a difference boosts fast jitter. The faster the wiggle, the bigger the rate it "
               "fakes. A gyro skips that step, so the inner loop gets a rate without that boost.")
        with self.S(txt, cite="M&C §12.2.1.1, p. 440", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(Indicate(noisy, color=CRIT, scale_factor=1.03), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Indicate(true, color=TGT, scale_factor=1.03), run_time=1.2)

        # why 2: the outer loop sees an almost ideal rate actuator and one integrator
        p = self.cascade_parts()
        allp = VGroup(*[p[k] for k in p])
        inner_g = VGroup(*[p[k] for k in ("s2", "a3", "pi", "a4", "tau", "plant", "fin", "gyro", "m2", "a5")])
        ideal = block(r"\approx 1", P3(0.3, 0.9), 2.6, h=1.15, color=BODY)
        ideal_w = wire([P3(-3.45, 0.9), P3(-1.0, 0.9)], OUT)
        ideal_w2 = wire([P3(1.6, 0.9), P3(3.45, 0.9)], WHITE)
        txt = ("Second, a well designed inner loop simply follows its command. The outer loop then sees an almost "
               "ideal rate actuator, followed by one integrator. Feedback Systems makes the same point for the motor "
               "drive.")
        with self.S(txt, cite="FBS §1.5, p. 1-17") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(allp)], keep=[hd], rt=1.2)
            self.play(Indicate(inner_g, color=BODY, scale_factor=1.03), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeOut(inner_g), FadeOut(p["a2"]), FadeIn(ideal), FadeIn(ideal_w), FadeIn(ideal_w2),
                      run_time=1.6)
            self.play(Indicate(p["int"], color=OUT, scale_factor=1.15), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Indicate(ideal, color=BODY, scale_factor=1.08), run_time=1.2)

        stand = Text("rate mode on the test stand", font_size=TS, color=BODY).move_to(P3(0.3, -0.5))
        order = VGroup(Text("1 · tune the inner loop", font_size=TS, color=BODY),
                       Text("2 · then the outer loop", font_size=TS, color=OUT)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to(P3(0.3, -2.3))
        txt = ("Third, you can tune the loops one at a time, starting with the inner loop. On the test stand, that is "
               "rate mode.")
        with self.S(txt, cite="FBS §1.5, p. 1-17") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(p["fout"]), FadeOut(p["est"]), FadeIn(order[0]), run_time=1.0)
            self.play(FadeIn(order[1]), run_time=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(stand), run_time=0.9)

        q = MathTex(r"\text{outer} \to \text{inner}:\ \ ?", font_size=60, color=OUT).move_to(P3(0, 0.3))
        with self.S("Time for a quick check. What does the outer loop send to the inner loop?", tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(QPAUSE)

        p = self.cascade_parts()
        allp = VGroup(*[p[k] for k in p])
        txt = "It sends a rate command, omega command. The outer loop never sets the torque itself."
        with self.S(txt, cite="lesson L5") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(allp)], keep=[hd], rt=1.0)
            self.play(Indicate(p["wcmd"], color=OUT, scale_factor=1.4), run_time=1.4)
            self.at(t, T[1][0])
            self.play(Indicate(p["tau"], color=BODY, scale_factor=1.4), run_time=1.2)

        key = VGroup(Text("inner: rate, fast", font_size=TX, color=BODY),
                     Text("outer: attitude, slower", font_size=TX, color=OUT)).arrange(RIGHT, buff=1.0).move_to(P3(0, -2.4))
        self.fitw(key, 12.4)
        txt = "The inner loop holds the rate, and it is fast. The outer loop holds the attitude, and it is slower."
        with self.S(txt, cite="lesson L5; FBS §12.6, p. 12-27", tone="key") as t:
            self.play(FadeIn(key), run_time=1.0)

    # ==================================================================
    # 2 · Bandwidth separation
    # ==================================================================
    def bode(self):
        pb = Plot(-5.9, 0.3, -2.3, 1.9, -1, 3, -2, 2, logx=True, logy=True)
        ws = np.logspace(-1, 3, 200)
        cT = pb.curve(ws, tin_mag(ws, WI2), BODY, 7)
        wl = np.logspace(-1, 2, 160)
        cL = pb.curve(wl, lout_mag(wl, K2, WI2), OUT, 7)
        fr = VGroup(pb.frame(), pb.hline(1.0))
        ticks = VGroup(*[MathTex(s, font_size=MS, color=GREY_B).move_to(P3(pb.X(v), pb.box[2] - 0.42))
                         for s, v in (("1", 1.0), ("10", 10.0), ("100", 100.0))])
        one = MathTex("1", font_size=MS, color=GREY_B).next_to(P3(pb.box[0], pb.Y(1.0)), LEFT, buff=0.15)
        wlab = MathTex(r"\omega", font_size=MS, color=GREY_B).move_to(P3(pb.box[1] + 0.05, pb.box[2] - 0.42))
        return pb, cT, cL, VGroup(fr, ticks, one, wlab)

    def ch_bandwidth(self):
        hd = self.heading("2 · Bandwidth separation")
        pb, cT, cL, fr = self.bode()
        lT = MathTex(r"|T_{in}|", font_size=MS, color=BODY).move_to(P3(pb.X(0.4), pb.Y(1.0) - 0.45))
        f1 = MathTex(r"T_{in} = \frac{L_{in}}{1 + L_{in}}", font_size=MT, color=BODY).move_to(P3(3.6, 1.9))
        txt = ("How much faster must the inner loop be? Start with the closed inner loop. Its rate follows the command "
               "through the closed loop. That is the loop gain, over one plus the loop gain.")
        with self.S(txt, cite="FBS §12.1, p. 12-3, Eq. (12.2)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(fr)], rt=1.0)
            self.at(t, T[1][0])
            self.play(Write(f1), run_time=1.5)

        f2 = MathTex(r"|L_{in}| \gg 1:\ \ T_{in} \approx 1", font_size=MT, color=BODY).move_to(P3(3.6, 0.5))
        vwi = VGroup(dashed(P3(pb.X(WI2), pb.box[2]), P3(pb.X(WI2), pb.box[3]), BODY, 4),
                     MathTex(r"\omega_i", font_size=MS, color=BODY).move_to(P3(pb.X(WI2) + 0.4, pb.box[3] - 0.3)))
        txt = ("When the loop gain is large, the closed inner loop is almost exactly one. The inner loop tracks its "
               "command. Above its crossover, it falls away.")
        with self.S(txt, cite="FBS §12.1, p. 12-4; §12.3, p. 12-13, Fig. 12.8") as t:
            T = self.sent_times(t, txt)
            self.play(Write(f2), run_time=1.4)
            self.at(t, T[1][0])
            self.play(Create(cT), FadeIn(lT), run_time=1.8)
            self.at(t, T[2][0])
            self.play(FadeIn(vwi), run_time=1.0)

        f3 = MathTex(r"L_{out} \approx \frac{k}{s}:\ \ \omega_c = k", font_size=MT, color=OUT).move_to(P3(3.6, -0.85))
        lL = MathTex(r"|L_{out}|", font_size=MS, color=OUT).move_to(P3(pb.X(0.33) + 0.85, pb.Y(lout_mag(0.33, K2, WI2))))
        dot = Dot(P3(pb.X(WC2), pb.Y(1.0)), radius=0.12, color=OUT)
        f4 = MathTex(rf"k = {K2:.0f},\ \omega_i = {WI2:.0f}:\ \ \omega_c = {WC2:.2f}", font_size=MS, color=OUT
                     ).move_to(P3(3.6, -2.2))
        self.fitw(f4, 5.8)
        txt = ("Now close the outer loop with a gain k. If the inner loop were perfect, the outer loop would see the "
               "gain k times an integrator. Its loop gain falls to one at omega equals k, which is the outer crossover.")
        with self.S(txt, cite="lesson L5; FBS §1.5, p. 1-17") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(Write(f3), run_time=1.4)
            self.at(t, T[2][0])
            self.play(Create(cL), FadeIn(lL), run_time=1.6)
            self.play(FadeIn(dot, scale=0.5), run_time=0.6)

        txt = ("Let's compute it with the real lag. Take k equal to four, and the inner loop at forty. The crossover "
               "is three point nine eight, almost exactly k.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(FadeIn(f4), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Indicate(dot, color=OUT, scale_factor=1.8), run_time=1.2)

        txt = ("Put simply, a fast inner loop leaves the outer design with one gain on an integrator. The outer "
               "speed is simply k. That picture only holds while k stays well below omega i.")
        with self.S(txt, cite="lesson L5", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(Indicate(f3, color=OUT, scale_factor=1.06), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Indicate(vwi, color=BODY, scale_factor=1.06), run_time=1.2)

        q = MathTex(r"\omega_i \to k\ \ ?", font_size=60, color=CRIT).move_to(P3(0, 0.3))
        with self.S("Before I show it. What happens when the inner loop is barely faster?", tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        ps = Plot(-5.8, 1.0, -2.2, 1.9, 0, T2, 0, 1.3)
        frs = VGroup(ps.frame(), ps.hline(1.0))
        cols = {10: TGT, 2: OUT, 1: CRIT}
        idx = np.r_[np.arange(0, STEPS[10].shape[0], 20), STEPS[10].shape[0] - 1]
        cs = {r: ps.curve(STEPS[r][idx, 0], STEPS[r][idx, 1], cols[r], 7) for r in RATIOS}
        names = {10: r"\omega_i = 10\,k", 2: r"\omega_i = 2\,k", 1: r"\omega_i = k"}
        leg = VGroup(*[MathTex(names[r], font_size=MT, color=cols[r]) for r in RATIOS]
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to(P3(4.0, 0.6))
        yl = Text("attitude", font_size=TS, color=GREY_B).move_to(P3(-4.7, 2.35))
        xl = MathTex(rf"t,\ {T2:.0f}\ \mathrm s", font_size=MS, color=GREY_B).move_to(P3(ps.box[1] - 0.2, ps.box[2] - 0.45))
        mdl = MathTex(r"T_{in} \approx \frac{\omega_i}{s + \omega_i}", font_size=MS, color=BODY).move_to(P3(4.0, -1.2))
        txt = ("Let's simulate it, with the inner loop as a first order lag. At ten times faster, the attitude settles "
               "smoothly. At twice as fast, it overshoots a little. At equal speed, it overshoots clearly.")
        with self.S(txt, cite="lesson L5 (inner-loop model)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(frs), FadeIn(yl), FadeIn(xl), FadeIn(mdl)], keep=[hd], rt=1.0)
            for i, r in enumerate(RATIOS):
                self.at(t, T[i + 1][0])
                self.play(Create(cs[r]), FadeIn(leg[i]), run_time=1.6)

        d8 = Text("damping: derivation D8", font_size=TS, color=GREY_B).move_to(P3(4.0, -2.2))
        self.fitw(d8, 5.2)
        txt = ("The two loops start to fight. The damping falls as k comes close to omega i. Derivation D eight asks "
               "you for the damping ratio.")
        with self.S(txt, cite="lesson L5 (D8)") as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(cs[1], color=CRIT, scale_factor=1.03), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(d8), run_time=0.8)

        fbs = VGroup(Text("book example:", font_size=TS, color=GREY_B),
                     Text("inner loop", font_size=TX, color=TGT),
                     Text("10 × outer bandwidth", font_size=TX, color=TGT)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        self.fitw(fbs, 5.0)
        fbs.move_to(P3(4.0, -1.35))
        txt = ("In one design example, Feedback Systems gives the inner loop ten times the bandwidth of the outer loop. "
               "And it treats "
               "the split as valid only when the inner loop is fast compared to the outer one.")
        with self.S(txt, cite="FBS §12.6, pp. 12-27–12-28") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(mdl), FadeOut(d8), FadeIn(fbs), run_time=1.0)
            self.play(Indicate(VGroup(cs[10], leg[0]), color=TGT, scale_factor=1.04), run_time=1.2)

        txt = "Keep the outer loop well below the inner one. The book's example uses a factor of ten."
        with self.S(txt, cite="FBS §12.6, pp. 12-27–12-28", tone="key") as t:
            self.play(Indicate(fbs[1:], color=TGT, scale_factor=1.08), run_time=1.2)

    # ==================================================================
    # 3 · The mixer
    # ==================================================================
    def ch_mixer(self):
        hd = self.heading("3 · The mixer")
        ins = VGroup(*[MathTex(f"T_{i + 1}", font_size=MT, color=BODY if MOTOR_CCW[i] else DMP) for i in range(4)]
                     ).arrange(DOWN, buff=0.4).move_to(P3(-4.6, -0.2))
        outs = VGroup(MathTex("T", font_size=MT, color=WHITE), MathTex(r"\tau_x", font_size=MT, color=WHITE),
                      MathTex(r"\tau_y", font_size=MT, color=WHITE), MathTex(r"\tau_z", font_size=MT, color=DMP)
                      ).arrange(DOWN, buff=0.35).move_to(P3(4.6, -0.2))
        box = block(r"M", P3(0, -0.2), 2.2, h=3.2, color=OUT, fs=60)
        lab = Text("mixer: a linear map", font_size=TX, color=OUT).move_to(P3(0, 2.0))
        wl = VGroup(*[wire([P3(-4.1, m.get_center()[1]), P3(-1.2, -0.2 + (m.get_center()[1] + 0.2) * 0.6)], GREY_B, 4)
                      for m in ins])
        wr = VGroup(*[wire([P3(1.2, -0.2 + (m.get_center()[1] + 0.2) * 0.6), P3(4.05, m.get_center()[1])], GREY_B, 4)
                      for m in outs])
        txt = ("Now for the output side. Your controllers ask for a total thrust and three body torques. The drone "
               "has four motor thrusts. The mixer is the linear map that connects them.")
        with self.S(txt, cite="Lee et al. §II, p. 2, Eq. (1); lesson L5") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd)], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(outs), FadeIn(wr), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(ins), FadeIn(wl), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(box), FadeIn(lab), run_time=1.0)

        c = P3(-3.2, -0.35)
        quad = quad_top(c)
        ax = VGroup(ok(arrow2(c + 0.3 * UP, c + 1.0 * UP, WHITE, 5, 0.2)), ok(arrow2(c + 0.3 * RIGHT, c + 1.0 * RIGHT, WHITE, 5, 0.2)))
        axl = VGroup(MathTex("x", font_size=MS, color=WHITE).move_to(c + np.array([0, 1.3, 0])),
                     MathTex("y", font_size=MS, color=WHITE).move_to(c + np.array([1.3, 0.05, 0])))
        frd = VGroup(Text("x forward, y right, z down", font_size=TS, color=WHITE),
                     Text("(seen from above)", font_size=TS, color=GREY_B)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to(P3(3.0, 2.1))
        geo = VGroup(MathTex(r"\text{motors at } (\pm d,\ \pm d)", font_size=MS, color=WHITE),
                     MathTex(r"d = l/\sqrt{2}", font_size=MS, color=WHITE)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to(P3(3.0, 0.55))
        txt = ("Here is the workspace layout, seen from above. The x axis points forward, y to the right, and z down. The "
               "motors sit on the diagonals, at plus or minus d, with d equal to l over root two.")
        with self.S(txt, cite="lesson L5 (workspace geometry)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(quad)], keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(ax), FadeIn(axl), FadeIn(frd), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(geo), run_time=1.0)

        spin = VGroup(Text("1, 2: counter-clockwise", font_size=TS, color=BODY),
                      Text("3, 4: clockwise", font_size=TS, color=DMP)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to(P3(3.0, -1.0))
        txt = ("Diagonal motors spin the same way. One pair turns counter clockwise, and the other pair clockwise.")
        with self.S(txt, cite="lesson L5; Lee et al. §I, p. 1; §II, p. 2") as t:
            T = self.sent_times(t, txt)
            self.play(Create(quad.arcs[0]), Create(quad.arcs[1]), run_time=1.2)
            self.at(t, T[1][0])
            self.play(Create(quad.arcs[2]), Create(quad.arcs[3]), FadeIn(spin), run_time=1.2)

        p1 = motor_pos(c, 0)
        thr = out_of_page(p1 + np.array([1.35, -0.35, 0]), TGT)
        thl = MathTex("T_1", font_size=MS, color=TGT).move_to(p1 + np.array([1.4, 0.3, 0]))
        lever = ok(DashedLine(c, p1 - 0.52 * np.array([1, 1, 0]) / np.sqrt(2), color=TGT, stroke_width=6,
                              dash_length=0.15))
        f_tau = MathTex(r"\boldsymbol\tau_i = \mathbf r_i \times (0,\,0,\,-T_i)", font_size=MT, color=TGT
                        ).move_to(P3(3.0, -2.4))
        self.fitw(f_tau, 6.6)
        txt = ("Each thrust pushes up, along minus z. It acts at the end of an arm, so it also makes a torque, the arm "
               "vector crossed with the thrust. That gives roll and pitch. Expand this product yourself.")
        with self.S(txt, cite="Lee et al. §II, p. 2; lesson L5") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(thr), FadeIn(thl), run_time=1.0)
            self.at(t, T[1][0])
            self.play(Create(lever), run_time=1.0)
            self.play(Write(f_tau), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Indicate(f_tau, color=TGT, scale_factor=1.06), run_time=1.2)

        # yaw from rotor drag (generic rotor, no frame: the sign in FRD is the learner's job)
        rc = P3(-3.2, 0.2)
        rotor = VGroup(ok(Circle(radius=1.3, color=BODY, stroke_width=5, fill_color="#13253d", fill_opacity=1).move_to(rc)),
                       ok(Line(rc + 1.1 * LEFT, rc + 1.1 * RIGHT, color=WHITE, stroke_width=8)))
        sp = ok(Arc(radius=1.65, start_angle=200 * D2R, angle=120 * D2R, arc_center=rc, color=BODY, stroke_width=7
                    ).add_tip(tip_length=0.24))
        re_ = ok(Arc(radius=1.65, start_angle=160 * D2R, angle=-120 * D2R, arc_center=rc, color=DMP, stroke_width=7
                     ).add_tip(tip_length=0.24))
        lre = Text("drag torque", font_size=TS, color=DMP).move_to(rc + np.array([0, 2.15, 0]))
        f_yaw = MathTex(r"|\tau_{z,i}| = k_{yaw}\,T_i", font_size=MT, color=DMP).move_to(P3(3.0, 1.4))
        txt = ("Yaw comes from rotor drag. Each rotor makes a drag torque about its axis. Its size is k yaw times "
               "the thrust.")
        with self.S(txt, cite="Demirbilek §II, p. 2; Lee et al. §II, p. 2; lesson L5") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(rotor)], keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(Create(re_), FadeIn(lre), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Write(f_yaw), run_time=1.4)

        sq = VGroup(Text("thrust ∝ speed²", font_size=TX, color=WHITE),
                    Text("drag torque ∝ speed²", font_size=TX, color=WHITE)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to(P3(3.0, -0.15))
        d7 = Text("sign in FRD: yours to find (D7)", font_size=TS, color=GREY_B).move_to(P3(3.0, -1.9))
        self.fitw(d7, 6.4)
        txt = ("Why a fixed ratio? Thrust and drag torque both grow with the square of the rotor speed. Find the sign "
               "for each spin yourself. Derivation D seven needs it.")
        with self.S(txt, cite="Demirbilek §II, pp. 1–2; Lee et al. §II, p. 2") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(FadeIn(sq), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(d7), run_time=0.9)

        c = P3(-3.2, -0.35)
        quad = quad_top(c, spins=True)
        q = MathTex(r"T_1 = T_2 = T_3 = T_4:\ \ \tau_z = \ ?", font_size=MS, color=DMP).move_to(P3(3.0, 1.0))
        self.fitw(q, 6.4)
        with self.S("Time for a quick check. All four motors give the same thrust. Is there any yaw torque?",
                    tone="question") as t:
            self.swap([FadeIn(quad), FadeIn(q)], keep=[hd], rt=1.2)
        self.wait(QPAUSE)

        ans = VGroup(Text("counter-clockwise pair", font_size=TS, color=BODY),
                     Text("cancels the clockwise pair", font_size=TS, color=DMP),
                     MathTex(r"\tau_z = 0", font_size=MT, color=WHITE)).arrange(DOWN, buff=0.25).move_to(P3(3.0, -1.0))
        txt = ("There is no yaw torque. The two pairs spin in opposite ways, so their drag torques cancel. That is why two "
               "rotors spin each way.")
        with self.S(txt, cite="lesson L5; Lee et al. §II, p. 2") as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(VGroup(quad.arcs[0], quad.arcs[1]), color=BODY, scale_factor=1.1), run_time=1.0)
            self.play(Indicate(VGroup(quad.arcs[2], quad.arcs[3]), color=DMP, scale_factor=1.1), run_time=1.0)
            self.play(FadeIn(ans), run_time=1.0)

        key = Text("four thrusts ↔ thrust and three torques", font_size=TX, color=OUT).move_to(P3(0, -2.75))
        self.fitw(key, 12.4)
        txt = "Four thrusts go in. Total thrust and three torques come out. One linear mapping links them."
        with self.S(txt, cite="Lee et al. §II, p. 2, Eq. (1)", tone="key") as t:
            self.play(FadeOut(ans), FadeOut(q), FadeIn(key), run_time=1.0)

    # ==================================================================
    # 4 · Yaw: the weak axis
    # ==================================================================
    def ch_yaw(self):
        hd = self.heading("4 · Yaw: the weak axis")
        icons = VGroup(Text("roll", font_size=40, color=WHITE), Text("pitch", font_size=40, color=WHITE),
                       Text("yaw", font_size=40, color=DMP)).arrange(RIGHT, buff=1.6).move_to(P3(0, 1.0))
        q = MathTex(r"\text{least authority?}", font_size=60, color=OUT).move_to(P3(0, -0.6))
        with self.S("Here is a question for you. Which axis has the least authority?", tone="question") as t:
            self.swap([FadeIn(hd), FadeIn(icons), FadeIn(q)], rt=1.0)
        self.wait(PAUSE)

        x0, y0 = -5.6, 0.6
        sc = 11.0 / D_LEE * 0.9
        bd = ok(Rectangle(width=D_LEE * sc, height=0.5, stroke_width=0, fill_color=BODY, fill_opacity=1)
                .move_to(P3(x0 + D_LEE * sc / 2, y0)))
        bc = ok(Rectangle(width=max(C_LEE * sc, 0.08), height=0.5, stroke_width=0, fill_color=DMP, fill_opacity=1)
                .move_to(P3(x0 + C_LEE * sc / 2, y0 - 1.2)))
        ld = MathTex(rf"d = {D_LEE:.3f}\ \mathrm m", font_size=MS, color=BODY).move_to(P3(x0 + 1.6, y0 + 0.65))
        lc = MathTex(rf"k_{{yaw}} = {C_LEE * 1e3:.0f}\ \mathrm{{mm}}", font_size=MS, color=DMP).move_to(P3(x0 + 2.1, y0 - 1.85))
        src = Text("Lee et al.: one quadrotor, drawn to scale", font_size=TS, color=GREY_B).move_to(P3(0, 2.3))
        txt = ("The answer is yaw. Let's check it on one real design. A paper by Lee and colleagues gives a quadrotor whose rotors sit zero point "
               "three one five meters from the center. Its yaw coefficient is only eight millimeters.")
        with self.S(txt, cite="Lee et al. §VII, p. 7") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(src)], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(GrowFromEdge(bd, LEFT), FadeIn(ld), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(bc), FadeIn(lc), run_time=1.0)

        rt = MathTex(rf"\frac{{d}}{{k_{{yaw}}}} = \frac{{{D_LEE:.3f}}}{{{C_LEE:.3f}}} \approx {RATIO4:.0f}",
                     font_size=MT, color=WHITE).move_to(P3(2.6, -1.6))
        txt = ("For the same change in thrust, roll and pitch scale with the distance d. Yaw scales with k yaw. Let's "
               "compute the ratio. It is about thirty nine.")
        with self.S(txt, cite="Lee et al. §II, p. 2, Eq. (1)") as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(bd, color=BODY, scale_factor=1.04), run_time=1.0)
            self.at(t, T[1][0])
            self.play(Indicate(bc, color=DMP, scale_factor=2.0), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Write(rt), run_time=1.5)

        key = Text("yaw has the least authority", font_size=TX, color=DMP).move_to(P3(-2.6, -2.75))
        txt = ("Yaw has the least authority, by far. The same change in one motor's thrust gives about thirty nine "
               "times less yaw torque than roll torque.")
        with self.S(txt, cite="lesson L5; Lee et al. §VII, p. 7", tone="key") as t:
            self.play(FadeIn(key), run_time=1.0)

    # ==================================================================
    # 5 · Allocation at the limits
    # ==================================================================
    def ch_alloc(self):
        hd = self.heading("5 · Allocation at the limits")
        B = Bars()
        axes = B.axes()
        lab = Text("motor thrusts, sorted", font_size=TS, color=GREY_B).move_to(P3(B.xc(1.5), 2.5))
        txt = ("In the workspace model, each motor only pushes, and only up to a maximum. So every thrust must stay inside a box, between a "
               "minimum and a maximum thrust.")
        with self.S(txt, cite="lesson L5") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(axes[0]), FadeIn(lab)], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(axes[1]), FadeIn(axes[3]), run_time=1.0)
            self.play(Create(axes[2]), FadeIn(axes[4]), run_time=1.0)

        a = ValueTracker(1.0)
        g = ValueTracker(0.0)
        bars = always_redraw(lambda: B.bars(g.get_value() * (BASE5 + a.get_value() * DYAW5)))
        cmd = VGroup(MathTex(rf"T = {CMD5[0]:.0f}\ \mathrm N,\ \ |\tau_z| = {abs(CMD5[3]):.2f}\ \mathrm{{N\,m}}",
                             font_size=MS, color=WHITE),
                     MathTex(rf"\tau_x = {CMD5[1]:.2f},\ \tau_y = {CMD5[2]:.2f}\ \mathrm{{N\,m}}",
                             font_size=MS, color=WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        self.fitw(cmd, 5.4)
        cmd.move_to(P3(3.75, 2.15))
        over = Text("one motor over the limit", font_size=TS, color=CRIT).move_to(P3(3.75, 0.6))
        txt = ("Let's take the notebook drone. Ask for eighteen newtons, some roll and pitch, and a strong yaw. One "
               "motor would need more than its maximum.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.add(bars)
            self.at(t, T[1][0])
            self.play(FadeIn(cmd), run_time=1.0)
            self.play(g.animate.set_value(1.0), run_time=1.8)
            self.at(t, T[2][0])
            self.play(FadeIn(over), run_time=0.9)

        q = MathTex(r"\text{give up: } T,\ \tau_x,\ \tau_y,\ \tau_z\ ?", font_size=MS, color=OUT).move_to(P3(3.75, -0.7))
        self.fitw(q, 5.4)
        with self.S("Before I show it. Which command do you give up?", tone="question") as t:
            self.play(FadeIn(q), run_time=1.0)
        self.wait(PAUSE)

        cd = P3(4.3, -1.6)
        side0 = drone_side(cd, 0.0, 0.7)
        side1 = drone_side(cd, 22.0, 0.7)
        yaw = ok(Arc(radius=0.55, start_angle=-20 * D2R, angle=300 * D2R, arc_center=cd + 1.45 * UP, color=DMP,
                     stroke_width=6).add_tip(tip_length=0.2))
        yaw.stretch(0.35, 1).move_to(cd + 1.3 * UP)
        txt = ("Give up the yaw first. The thrust points along the body's z axis. Roll and pitch tilt it, and that steers the drone. Yaw "
               "only turns the body about that axis, so the thrust direction stays the same.")
        with self.S(txt, cite="Lee et al. §II, pp. 1–2; lesson L5") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(over), FadeOut(q), FadeIn(side0), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Transform(side0, side1), run_time=1.5)
            self.play(Transform(side0, drone_side(cd, 0.0, 0.7)), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Create(yaw), run_time=1.2)

        al = MathTex(r"\tau_z \to \alpha\,\tau_z,\ \ \alpha \in [0, 1]", font_size=MS, color=DMP).move_to(P3(3.75, 0.55))
        self.fitw(al, 5.4)
        txt = ("Keep the thrust, the roll and the pitch. Scale only the yaw, by the largest factor alpha that fits. "
               "Every motor thrust is linear in alpha, so the limit is the smallest of four.")
        with self.S(txt, cite="lesson L5") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(side0), FadeOut(yaw), FadeIn(al), run_time=1.0)
            self.at(t, T[1][0])
            self.play(a.animate.set_value(ALPHA5), run_time=2.5, rate_func=smooth)
        bars.clear_updaters()

        kept = VGroup(MathTex(r"T,\ \tau_x,\ \tau_y:\ \text{exact}", font_size=MS, color=TGT),
                      MathTex(r"\tau_z:\ \text{about half}", font_size=MS, color=DMP)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to(P3(3.75, -1.2))
        txt = "In this example, about half of the yaw survives. Total thrust, roll and pitch stay exactly as commanded."
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(kept[1]), run_time=0.9)
            self.at(t, T[1][0])
            self.play(FadeIn(kept[0]), run_time=0.9)

        txt = ("In plain words, the drone still goes where you steer it. Only its heading turns more slowly for a "
               "moment.")
        with self.S(txt, cite="lesson L5", tone="plain") as t:
            self.play(Indicate(kept[0], color=TGT, scale_factor=1.06), run_time=1.0)
            self.play(Indicate(kept[1], color=DMP, scale_factor=1.06), run_time=1.0)

        q = MathTex(r"\tau_z = 0\ \text{does not fit?}", font_size=60, color=OUT).move_to(P3(0, 0.3))
        with self.S("Time for a quick check. Even zero yaw does not fit. What goes next?", tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(QPAUSE)

        steps = VGroup(Text("1 · clip the total thrust", font_size=TX, color=WHITE),
                       Text("2 · full command fits? use it", font_size=TX, color=WHITE),
                       Text("3 · else scale yaw (α)", font_size=TX, color=DMP),
                       Text("4 · else scale roll and pitch together (β)", font_size=TX, color=OUT)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        self.fitw(steps, 12.0)
        steps.move_to(center_of(CBOX))
        txt = ("Roll and pitch, scaled down together by one factor. Here is the whole order of the workspace "
               "allocator.")
        with self.S(txt, cite="lesson L5") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(steps[3])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(steps[0]), run_time=0.7)
            self.play(FadeIn(steps[1]), run_time=0.7)
            self.play(FadeIn(steps[2]), run_time=0.7)

        txt = "The yaw gives way first. Roll and pitch give way together, and only when they must."
        with self.S(txt, cite="lesson L5", tone="key") as t:
            self.play(Indicate(steps[2], color=DMP, scale_factor=1.05), run_time=1.0)
            self.play(Indicate(steps[3], color=OUT, scale_factor=1.05), run_time=1.0)

    # ==================================================================
    # Recap
    # ==================================================================
    def thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cell(i, row):
            cx = CX0 + cw * i + cw / 2 if row == 0 else (-2.6 if i == 0 else 2.6)
            return np.array([cx, 1.65 if row == 0 else -1.35, 0])

        def cap(m, text, color=WHITE, w=None):
            t = Text(text, font_size=TS, color=color)
            self.fitw(t, w or (cw - 0.3))
            return t.move_to(m + np.array([0, -1.2, 0]))
        # 1 nested loops
        m = cell(0, 0)
        g = VGroup(ok(RoundedRectangle(width=3.4, height=1.6, corner_radius=0.2, stroke_color=OUT, stroke_width=5).move_to(m + 0.1 * UP)),
                   ok(RoundedRectangle(width=1.9, height=0.75, corner_radius=0.15, stroke_color=BODY, stroke_width=5).move_to(m)))
        out.append(VGroup(g, cap(m, "rate inside attitude")))
        # 2 step responses
        m = cell(1, 0)
        ps = Plot(m[0] - 1.6, m[0] + 1.6, m[1] - 0.75, m[1] + 0.85, 0, T2, 0, 1.3)
        idx = np.r_[np.arange(0, STEPS[10].shape[0], 40), STEPS[10].shape[0] - 1]
        g = VGroup(ps.frame(), ps.curve(STEPS[10][idx, 0], STEPS[10][idx, 1], TGT, 5),
                   ps.curve(STEPS[1][idx, 0], STEPS[1][idx, 1], CRIT, 5))
        out.append(VGroup(g, cap(m, "inner much faster")))
        # 3 mixer
        m = cell(2, 0)
        q = quad_top(m + 0.1 * UP, a=0.55, r=0.24, nums=False, sw=6)
        out.append(VGroup(q, cap(m, "mixer: a linear map")))
        # 4 yaw is weak
        m = cell(0, 1)
        g = VGroup(ok(Rectangle(width=3.2, height=0.35, stroke_width=0, fill_color=BODY, fill_opacity=1).move_to(m + np.array([0, 0.3, 0]))),
                   ok(Rectangle(width=0.1, height=0.35, stroke_width=0, fill_color=DMP, fill_opacity=1).move_to(m + np.array([-1.55, -0.3, 0]))))
        out.append(VGroup(g, cap(m, "yaw: least authority", DMP, 4.9)))
        # 5 bars, yaw scaled
        m = cell(1, 1)
        B = Bars(x0=m[0] - 2.0, y0=m[1] - 0.75, y1=m[1] + 0.9, w=0.4, gap=0.65)
        g = VGroup(B.bars(GOT5), dashed([m[0] - 2.0, B.Y(TMAX5), 0], [m[0] - 2.0 + 0.75 + 3 * 0.65 + 0.4, B.Y(TMAX5), 0], CRIT, 4))
        out.append(VGroup(g, cap(m, "at the limit: yaw first", w=4.9)))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("The inner loop holds the rate from the gyro, and the outer loop turns attitude error into a rate "
               "command. Keep the inner loop much faster, ten times in the book's example, or the damping drops. The mixer maps four "
               "thrusts to thrust and three torques. Yaw is its weakest axis. And at the limits, yaw gives way first.")
        with self.S(txt, cite="FBS §1.5, p. 1-17; §12.6, p. 12-28; M&C p. 440; Lee et al. §II, §VII; lesson L5",
                    tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][0], color=OUT, scale_factor=1.06), run_time=0.9)
            for k in range(1, 5):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=OUT),
                     Text("cascade_tfs, tune_cascade, mixer_matrix, allocate", font_size=TX, color=GREY_B),
                     Text("gnclab check m07.L5  ·  on paper: D7, D8", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        with self.S("Next, open the lesson notebook. Build the cascade, its tuning, the mixer and the allocator, and "
                    "run the lesson check. Then derive D seven and D eight on paper.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
