"""m06.L2 - Sensor models and Allan variance (animated lecture).

Built on the approved M01 lectures and M04 L1 / M06 L1 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M06):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy from the same values the narration uses
  (asserted below): a simulated gyro at rest (one sample per second, six hours), the spread of
  two thousand integrated white-noise runs, the cluster means of a short excerpt, the counts of
  back-to-back and overlapping cluster differences, the Allan deviation of the six-hour record,
  the accelerometer reading of a level and a yawed drone, the size of the specific force of an
  accelerating drone, and the RMS star distance of a square field of view;
- after every animation a layout check reports content outside the grid, text below the phone
  minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m06.py, lesson m06 L2): the lecture never says or shows how the
per-sample white noise or the bias step scales with the sample interval (the lesson's open question
before simulate_gyro; drills g_sample_std, g_arw_convert): it states only, as the lesson does, that
one spread scales with 1/sqrt(dt) and the other with sqrt(dt), and leaves which is which to the
learner. The simulated gyro below samples once per second, so no dt factor appears in this file.
It never shows the Allan variance of white noise or of a random walk as a formula (derivations D3,
D4); it shows the slopes -1/2 and +1/2, reads N at tau = 1 s as the lesson's table does, and points
to D4 for where K is read: no +1/2 line is anchored to K, and sigma_u is never shown as a number.
It works no ARW-to-angle conversion and no datasheet unit conversion (drills g_angle_rw,
g_arw_convert; the sqrt(t) growth is shown as a ratio of simulated spreads), and no reading at
another tau (drills g_allan_white_read, g_allan_rrw_read). It shows no accelerometer reading of a
tilted drone and no roll or pitch from f_B (drills g_accel_reading, g_accel_tilt): only the level
case of the lesson and a pure yaw. It does not answer the "Check yourself" questions (sample rate
doubled; why the overlapping estimator is preferred) or the notebook question on where the curve
leaves the -1/2 line. Inside this file the Allan deviation is computed from second differences of
the integrated angle (equal to the cluster-mean difference, checked at sample points), not with the
lesson's cluster-mean recipe; the cluster-mean definition appears only on a 40-sample excerpt.

Course conventions (lesson m06 L2): omega_meas = omega + beta + eta_v, beta_dot = eta_u, white noises
with E[eta(t) eta(s)] = sigma^2 delta(t - s) (M&C Eqs. 4.31-4.32); tau = m dt; Allan variance
sigma^2(tau) = 1/2 E[(ybar_(k+m) - ybar_k)^2]; f_B = A_BN (a_N - g_N), N = NED, B = FRD,
g_N = [0, 0, +g]; m_B = A_BN m_N + b_hi + noise; q_meas = dq(dtheta) (x) q_true, dtheta in body axes.
Every cited narration block is listed in L2_sensor_models.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np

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
TRUE_C = WHITE                    # truth, data points, the vehicle
NV = "#58c4dd"                    # white rate noise eta_v, its slope -1/2, cross-boresight axes
BU = YELLOW                       # the bias beta, eta_u, its slope +1/2, highlights, cluster means
NC = GREY_B                       # axes, captions
DIFF = RED                        # differences, gravity, roll error, warnings
FC = GREEN                        # specific force (what the accelerometer feels)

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
# numbers (numpy only); narration and screen use exactly these
# ----------------------------------------------------------------------------
# intro (Wheeler et al. 2022, p. 1): RNP 10 = 10 nmi (95 %); a 10-h flight -> 1 nmi per hour
assert 10 / 10 == 1.0

# the simulated gyro: one sample per second (DT = 1 s), six hours at rest, true rate zero.
DT = 1.0
SV = 1.0e-6                       # sigma_v, rad/s^(1/2)
SU = 2.0e-8                       # sigma_u, rad/s^(3/2) (never shown as a number)
N6 = int(6 * 3600 / DT)
assert N6 == 21600
_rng = np.random.default_rng(31)                          # one record; see sources.md
ETA_V = SV * _rng.standard_normal(N6)                     # white-noise samples (DT = 1 s)
BETA = 4.0e-6 + np.cumsum(SU * _rng.standard_normal(N6))  # wandering bias (DT = 1 s)
Y6 = BETA + ETA_V                                         # gyro output at rest
assert np.ptp(BETA) > 2 * np.std(ETA_V)                   # the wander is visible above the fuzz


def adev_second_diff(y, ms, dt=DT):
    """Overlapping Allan deviation from second differences of the integrated angle
    theta_k = dt * sum(y[:k]): (theta_(k+2m) - 2 theta_(k+m) + theta_k) / tau = ybar_(k+m) - ybar_k."""
    th = np.concatenate([[0.0], np.cumsum(y)]) * dt
    out = []
    for m in ms:
        d = th[2 * m:] - 2 * th[m:-m] + th[:-2 * m]
        out.append(np.sqrt(np.mean(d ** 2) / (2 * (m * dt) ** 2)))
    return np.array(out)


# equivalence with the cluster-mean definition (a few sample points only)
_th = np.concatenate([[0.0], np.cumsum(Y6)]) * DT
for _m, _k in ((1, 5), (8, 300), (600, 9000), (3600, 14000)):
    _lhs = (_th[_k + 2 * _m] - 2 * _th[_k + _m] + _th[_k]) / (_m * DT)
    _rhs = Y6[_k + _m:_k + 2 * _m].mean() - Y6[_k:_k + _m].mean()
    assert abs(_lhs - _rhs) < 1e-12

MS6 = np.unique(np.round(np.logspace(0, np.log10(N6 // 4), 34)).astype(int))
TAU6 = MS6 * DT
AD6 = adev_second_diff(Y6, MS6)
assert MS6[0] == 1 and TAU6[-1] == 5400
SIG1 = AD6[0]
assert abs(SIG1 / SV - 1) < 0.03                          # sigma(1 s) reads sigma_v
assert f"{SIG1 * 1e6:.2f}" in ("0.98", "0.99", "1.00", "1.01", "1.02")
_lt, _la = np.log10(TAU6), np.log10(AD6)
SLOPE_L = np.polyfit(_lt[TAU6 <= 20], _la[TAU6 <= 20], 1)[0]
SLOPE_R = np.polyfit(_lt[TAU6 >= 1500], _la[TAU6 >= 1500], 1)[0]
assert abs(SLOPE_L + 0.5) < 0.05 and abs(SLOPE_R - 0.5) < 0.15
I_MIN = int(np.argmin(AD6))
assert 30 < TAU6[I_MIN] < 400 and AD6[-1] > 3 * AD6[I_MIN]      # the curve turns and rises
I_LEFT = int(np.sum(TAU6 <= 60))                                # points shown before the prediction

# overlapping versus back-to-back differences: 6 h at 1 Hz, clusters of one hour (lesson: N - 2m + 1, N/m - 1)
M_H = int(3600 / DT)
N_OVL = len(_th[2 * M_H:])
N_B2B = N6 // M_H - 1
assert N_OVL == N6 - 2 * M_H + 1 == 14401 and N_B2B == 5

# chapter 1: two thousand gyros at rest, white noise only, integrated to an angle (Wheeler Eq. 7)
_rng1 = np.random.default_rng(3)
T1 = 400
RUNS = np.cumsum(SV * _rng1.standard_normal((2000, T1)), axis=1) * DT
S100, S400 = np.std(RUNS[:, 99]), np.std(RUNS[:, 399])
RATIO4 = S400 / S100
assert 1.9 < RATIO4 < 2.1 and f"{RATIO4:.1f}" == "2.0"
assert abs(S400 / (SV * np.sqrt(400 * DT)) - 1) < 0.05            # spread = sigma_v sqrt(t)
SHOW1 = RUNS[:28]

# chapter 2: an illustration of white noise on a fine grid and of the window average (no scaling shown)
_rng2 = np.random.default_rng(5)
FINE = _rng2.standard_normal(150)
WIN = 50                                                         # three windows of 50 fine points
AVG2 = FINE.reshape(3, WIN).mean(axis=1)
WALK2 = np.cumsum(_rng2.standard_normal(150)) * 0.18

# chapter 3: a 40-sample excerpt, clusters of m = 8
K0, MEX = 4907, 8     # an excerpt whose four mean differences are all > 1 micro-rad/s (visible arrows)
EX = Y6[K0:K0 + 5 * MEX]
EXM = EX.reshape(5, MEX).mean(axis=1)
assert np.abs(np.diff(EXM)).min() > 1.0e-6

# chapter 5: accelerometer f_B = A_BN (a_N - g_N), N = NED, B = FRD (Sola Eq. 231 with R_t^T = A_BN)
G0 = 9.81
G_N = np.array([0.0, 0.0, G0])


def R3(psi):
    c, s = np.cos(psi), np.sin(psi)
    return np.array([[c, s, 0.0], [-s, c, 0.0], [0.0, 0.0, 1.0]])


F_LEVEL = R3(0.0) @ (np.zeros(3) - G_N)
F_YAW = R3(90 * D2R) @ (np.zeros(3) - G_N)
assert np.allclose(F_LEVEL, [0, 0, -G0]) and np.allclose(F_YAW, F_LEVEL, atol=1e-12)
A_ACC = np.array([3.0, 0.0, 0.0])                                 # 3 m/s^2 toward north
F_ACC = np.linalg.norm(A_ACC - G_N)
assert f"{F_ACC:.2f}" == "10.26"

# chapter 6: RMS star distance of a 10 x 10 deg field of view (M&C Eq. 4.7), checked by sampling
BMAX = 5.0 * D2R
B_RMS = 2 * BMAX / np.sqrt(6)
_st = np.random.default_rng(8).uniform(-BMAX, BMAX, (200000, 2))
assert abs(np.sqrt(np.mean(np.sum(_st ** 2, axis=1))) / B_RMS - 1) < 0.01
ROLL_X = 1 / B_RMS
assert f"{B_RMS / D2R:.1f}" == "4.1" and round(ROLL_X) == 14
STARS = np.array([[-0.72, 0.55], [0.35, 0.78], [0.8, -0.2], [-0.3, -0.65], [0.15, 0.1], [-0.85, -0.35],
                  [0.6, -0.8]])


# ----------------------------------------------------------------------------
# drawing helpers (as in M04 L1 / M06 L1)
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
    box = RoundedRectangle(width=w, height=h, corner_radius=0.12, stroke_color=color, stroke_width=5,
                           fill_color="#13253d", fill_opacity=1)
    box.audit_ok = True
    return VGroup(box, Text(text, font_size=fs, color=color).move_to(box))


def trace(vals, x0, x1, yc, k, color, sw=4, opacity=1.0):
    xs = np.linspace(x0, x1, len(vals))
    return polyline([[x, yc + k * v, 0] for x, v in zip(xs, vals)], color, sw, opacity)


def plane_icon(c, s=1.0, color=WHITE):
    pts = [(0.62, 0), (0.42, 0.07), (0.08, 0.07), (-0.12, 0.42), (-0.26, 0.42), (-0.14, 0.07), (-0.44, 0.07),
           (-0.56, 0.22), (-0.66, 0.22), (-0.58, 0), (-0.66, -0.22), (-0.56, -0.22), (-0.44, -0.07),
           (-0.14, -0.07), (-0.26, -0.42), (-0.12, -0.42), (0.08, -0.07), (0.42, -0.07)]
    p = Polygon(*[np.array([x * s, y * s, 0]) + c for x, y in pts], color=color, stroke_width=4,
                fill_color=color, fill_opacity=1)
    p.audit_ok = True
    return p


def drone_side(c, color=WHITE):
    """Side view of a quadcopter standing on the floor (two rotors visible)."""
    g = VGroup(ok(RoundedRectangle(width=1.5, height=0.36, corner_radius=0.08, stroke_color=color, stroke_width=4,
                                   fill_color="#2a3b55", fill_opacity=1).move_to(c)),
               ok(Line(c + np.array([-0.75, 0.1, 0]), c + np.array([-1.35, 0.25, 0]), color=color, stroke_width=5)),
               ok(Line(c + np.array([0.75, 0.1, 0]), c + np.array([1.35, 0.25, 0]), color=color, stroke_width=5)),
               ok(Ellipse(width=1.0, height=0.16, color=color, stroke_width=4).move_to(c + np.array([-1.35, 0.36, 0]))),
               ok(Ellipse(width=1.0, height=0.16, color=color, stroke_width=4).move_to(c + np.array([1.35, 0.36, 0]))),
               ok(Line(c + np.array([-0.5, -0.18, 0]), c + np.array([-0.7, -0.55, 0]), color=color, stroke_width=4)),
               ok(Line(c + np.array([0.5, -0.18, 0]), c + np.array([0.7, -0.55, 0]), color=color, stroke_width=4)))
    return g


def drone_top(c, r=1.25, color=WHITE, motor=None):
    """Top view of an X quadcopter; the front marker points to +x (scene right)."""
    g = VGroup()
    for a in (45, 135, 225, 315):
        g.add(ok(Line(c, c + r * dirv(a), color=color, stroke_width=6)))
    for a in (45, 135, 225, 315):
        g.add(ok(Circle(radius=0.36, color=motor or color, stroke_width=5).move_to(c + r * dirv(a))))
    g.add(ok(Square(side_length=0.5, color=color, stroke_width=4, fill_color="#2a3b55", fill_opacity=1).move_to(c)))
    g.add(ok(Triangle(color=BU, fill_color=BU, fill_opacity=1, stroke_width=4).scale(0.17).rotate(-PI / 2)
             .move_to(c + 0.55 * RIGHT)))
    return g


def into_screen(c, r=0.22, color=DIFF):
    g = VGroup(ok(Circle(radius=r, color=color, stroke_width=5).move_to(c)),
               ok(Line(c + r * 0.7 * dirv(45), c + r * 0.7 * dirv(225), color=color, stroke_width=5)),
               ok(Line(c + r * 0.7 * dirv(135), c + r * 0.7 * dirv(315), color=color, stroke_width=5)))
    return g


class Lecture(LectureScene):
    lecture_id = "m06.L2"
    title = "Sensor models and Allan variance"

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
        self.ch_gyro()
        self.ch_sample()
        self.ch_allan()
        self.ch_read()
        self.ch_gravity()
        self.ch_tracker()
        self.ch_recap()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def gyro_trace(self, x0, x1, yc, k=0.22, step=12):
        """The six-hour record (every step-th sample) and the true bias, in micro-rad/s around the mean bias."""
        off = BETA.mean()
        out = trace((Y6[::step] - off) * 1e6, x0, x1, yc, k, NV, 4, 0.8)
        bias = trace((BETA[::step] - off) * 1e6, x0, x1, yc, k, BU, 7)
        zero = dashed([x0, yc - k * off * 1e6, 0], [x1, yc - k * off * 1e6, 0], NC, 4)
        assert abs(k * (Y6 - off).max() * 1e6) < 1.9 and abs(k * (Y6 - off).min() * 1e6) < 1.9
        return out, bias, zero

    def fan(self, x0, x1, yc, ky, n=None):
        """Integrated white noise: drawn runs and the +-sigma_v sqrt(t) envelope (computed)."""
        ts = np.arange(1, T1 + 1)
        kx = (x1 - x0) / T1
        runs = VGroup(*[polyline([[x0 + kx * tt, yc + ky * v, 0] for tt, v in zip(ts[::4], r[::4])], NV, 4, 0.45)
                        for r in SHOW1[:n]])
        runs.audit_ok = True
        env = VGroup(*[polyline([[x0 + kx * tt, yc + s * ky * SV * np.sqrt(tt), 0] for tt in ts[::4]], BU, 7)
                       for s in (1, -1)])
        assert ky * np.abs(SHOW1).max() < 2.3
        return runs, env, kx

    def allan_axes(self):
        """Log-log axes for the Allan deviation, decade length KD in both directions (true slopes)."""
        KD = 2.75
        PX0, PY0, LY0 = -5.3, -2.35, -1.1

        def P(tau, sig):
            return np.array([PX0 + KD * np.log10(tau), PY0 + KD * (np.log10(sig / 1e-6) - LY0), 0.0])
        top = PY0 + KD * 1.35
        right = PX0 + KD * 3.8
        ax = VGroup(ok(arrow2([PX0, PY0, 0], [right + 0.3, PY0, 0], NC, 5, 0.2)),
                    ok(arrow2([PX0, PY0, 0], [PX0, top + 0.25, 0], NC, 5, 0.2)))
        ticks = VGroup()
        for d, lab in ((0, "1"), (1, "10"), (2, "100"), (3, "1000")):
            x = PX0 + KD * d
            ticks.add(ok(Line([x, PY0 - 0.1, 0], [x, PY0 + 0.1, 0], color=NC, stroke_width=4)))
            ticks.add(MathTex(lab, font_size=MS, color=NC).move_to([x, PY0 - 0.42, 0]))
        for v, lab in ((0.1, "0.1"), (1.0, "1")):
            y = P(1, v * 1e-6)[1]
            ticks.add(ok(Line([PX0 - 0.1, y, 0], [PX0 + 0.1, y, 0], color=NC, stroke_width=4)))
            ticks.add(MathTex(lab, font_size=MS, color=NC).next_to([PX0 - 0.12, y, 0], LEFT, buff=0.12))
        xl = MathTex(r"\tau\ (\mathrm{s})", font_size=MS, color=NC).move_to([right - 0.2, PY0 - 0.42, 0])
        yl = MathTex(r"\sigma(\tau)\ \ (\mu\mathrm{rad/s})", font_size=MS, color=NC)
        yl.next_to([PX0 + 0.2, top + 0.15, 0], RIGHT, buff=0.1)
        dots = VGroup(*[Dot(P(tt, s), radius=0.07, color=TRUE_C) for tt, s in zip(TAU6, AD6)])
        for d_ in dots:
            d_.audit_ok = True
        curve = polyline([P(tt, s) for tt, s in zip(TAU6, AD6)], TRUE_C, 4, 0.6)
        return VGroup(ax, ticks, xl, yl), dots, curve, P

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 6 · about 8 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(card, CX1 - CX0 - 0.6)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.mark_small(card[0])

        # a flight without satellite navigation: the uncertainty circle grows with time
        x_a, x_b, yp = -4.6, 4.2, -0.2
        path = dashed([x_a - 0.8, yp, 0], [x_b + 1.0, yp, 0], NC, 4)
        prog = ValueTracker(0.0)

        def plane_pos():
            s = prog.get_value()
            return np.array([x_a + (x_b - x_a) * s, yp + 0.25 * np.sin(2.2 * np.pi * s) * s, 0])
        plane = always_redraw(lambda: plane_icon(plane_pos(), 1.0))
        circ = always_redraw(lambda: ok(Circle(radius=0.15 + 1.25 * prog.get_value(), color=DIFF, stroke_width=5)
                                        .move_to(plane_pos())))
        top = Text("ocean route · no satellite navigation", font_size=TS, color=GREY_B).move_to([0, 2.4, 0])
        rnp = VGroup(Text("error < 10 nautical miles (95 %)", font_size=TX, color=DIFF),
                     Text("10 h flight: 1 nautical mile per hour", font_size=TX, color=WHITE)).arrange(DOWN, buff=0.25)
        self.fitw(rnp, CX1 - CX0 - 0.4)
        rnp.move_to([0, -2.35, 0])
        txt = ("Welcome to Module six, lesson two. Picture a ten hour flight across an ocean, with no satellite "
               "navigation. On many ocean routes, the FAA requires a position error below ten nautical miles, with "
               "ninety five percent confidence. Over ten hours, that is one nautical mile per hour.")
        with self.S(txt, cite="Wheeler et al. 2022, §I, p. 1") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, max(0.0, T[1][0] - 0.2))
            self.play(FadeOut(card), FadeIn(path), FadeIn(plane), FadeIn(circ), FadeIn(top), run_time=1.0)
            self.play(prog.animate.set_value(0.55), run_time=2.5, rate_func=linear)
            self.at(t, T[2][0])
            self.play(FadeIn(rnp[0]), prog.animate.set_value(0.8), run_time=1.5, rate_func=linear)
            self.at(t, T[3][0])
            self.play(FadeIn(rnp[1]), prog.animate.set_value(1.0), run_time=1.5, rate_func=linear)

        nav = VGroup(Text("the gyro errors set the limit", font_size=TX, color=WHITE),
                     Text("navigation grade: drift < 0.01 deg/h", font_size=TX, color=BU)).arrange(DOWN, buff=0.25)
        self.fitw(nav, CX1 - CX0 - 0.4)
        nav.move_to([0, -2.35, 0])
        src = Text("source: Wheeler et al. 2022", font_size=TS, color=GREY_B).move_to([0, 1.7, 0])
        txt = ("Without outside fixes, the gyro errors set this limit. By a common rule, a navigation grade gyro drifts "
               "less than one hundredth of a degree per hour. Today you learn to model such errors, and to measure them.")
        with self.S(txt, cite="Wheeler et al. 2022, §I, pp. 1–2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(nav[0]), FadeIn(src)], keep=[path, plane, circ, top], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(nav[1]), run_time=1.0)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module six, lesson two. Lesson one gave you the extended Kalman filter. Today you build the "
               "sensor models that feed it. In lesson four, these models drive an attitude filter.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[1], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[0], color=GREY_B, scale_factor=1.06), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[3], color=GREY_B, scale_factor=1.06), run_time=1.2)

        # recap of M06 L1 -------------------------------------------------------
        h_back = band_title("From lesson 1")
        th = self.l1_thumbs()
        txt = ("First, a short look back. The mean rides the curve, and the covariance rides the tangent line. Wrap "
               "every angle innovation. And the tangent line works only close to the estimate.")
        with self.S(txt, cite="M&C §12.3.7.2, p. 467, Table 12.3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Text("1 · simulate a gyro with angle random walk", font_size=TX),
            Text("and a wandering bias", font_size=TX),
            Text("2 · read its noise levels", font_size=TX),
            Text("from an Allan deviation plot", font_size=TX),
            Text("3 · model accelerometer, magnetometer", font_size=TX),
            Text("and star tracker as attitude sensors", font_size=TX),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        for k in (1, 3, 5):
            goals[k].shift(0.45 * RIGHT)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. You simulate a gyro with angle random walk and a wandering bias. You read its "
               "noise levels from an Allan deviation plot. And you model an accelerometer, a magnetometer and a star "
               "tracker as attitude sensors.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k, grp in enumerate((goals[0:2], goals[2:4], goals[4:6])):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(grp, shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["Two ways a gyro lies", "A sample is an average", "Allan variance", "Reading the Allan plot",
                        "Gravity knows down, not north", "The star tracker", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Six short ideas, then a recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l1_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.15)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.45, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.45, 0])

        def two(a, b):
            return VGroup(Text(a, font_size=TS), Text(b, font_size=TS)).arrange(DOWN, buff=0.12)
        # 1: curve and tangent
        c = mid(0) + np.array([-1.3, -0.95, 0])
        kx, ky = 1.1, 0.34
        xs = np.linspace(0.0, 2.4, 60)
        g = VGroup(polyline([c + np.array([kx * x, ky * x * x, 0]) for x in xs], WHITE, 6),
                   polyline([c + np.array([kx * x, ky * (2 * x - 1), 0]) for x in (0.35, 2.1)], NV, 5),
                   Dot(c + np.array([kx, ky, 0]), radius=0.08, color=BU))
        out.append(VGroup(g, cap(0, two("mean: curve", "P: tangent"))))
        # 2: wrapped versus raw angle difference
        c = mid(1) + np.array([0.9, -0.1, 0])
        a0 = 170 * D2R
        g = VGroup(dashed(c, c + 2.2 * LEFT, NC, 4),
                   ok(Line(c, c + 2.0 * np.array([np.cos(a0), np.sin(a0), 0]), color=BU, stroke_width=5)),
                   ok(Line(c, c + 2.0 * np.array([np.cos(-a0), np.sin(-a0), 0]), color=WHITE, stroke_width=5)),
                   ok(Arc(radius=0.5, start_angle=a0, angle=-2 * a0, arc_center=c, color=DIFF, stroke_width=5)),
                   ok(Arc(radius=1.7, start_angle=a0, angle=2 * (np.pi - a0), arc_center=c, color=FC, stroke_width=6)))
        out.append(VGroup(g, cap(1, two("wrap angle", "innovations"))))
        # 3: the tangent leaves the curve far from the estimate
        c = mid(2) + np.array([-1.3, -0.95, 0])
        g = VGroup(polyline([c + np.array([kx * x, ky * x * x, 0]) for x in xs], WHITE, 6),
                   polyline([c + np.array([kx * x, ky * (2 * x - 1), 0]) for x in (0.5, 2.4)], NV, 5),
                   Dot(c + np.array([kx, ky, 0]), radius=0.08, color=BU),
                   ok(Line(c + np.array([kx * 2.4, ky * 3.8, 0]), c + np.array([kx * 2.4, ky * 5.76, 0]),
                           color=DIFF, stroke_width=6)))
        out.append(VGroup(g, cap(2, two("good only near", "the estimate"))))
        return out

    # ==================================================================
    # 1 · Two ways a gyro lies
    # ==================================================================
    def ch_gyro(self):
        hd = self.heading("1 · Two ways a gyro lies")
        x0, x1, yc = CX0 + 0.3, -0.4, 0.75
        out, bias, zero = self.gyro_trace(x0, x1, yc)
        lab_o = Text("output", font_size=TS, color=NV).move_to([x0 + 1.0, 2.55, 0])
        lab_b = MathTex(r"\beta", font_size=MT, color=BU).move_to([x1 - 0.25, 2.45, 0])
        lab_z = Text("true rate 0", font_size=TS, color=NC).move_to([LX, -1.55, 0])
        cap = Text("simulated · 6 h, no rotation", font_size=TS, color=NC).move_to([LX, -2.6, 0])
        eq1 = MathTex(r"\tilde\omega", r"=", r"\omega", r"+", r"\beta", r"+", r"\eta_v", font_size=60)
        eq1[4].set_color(BU)
        eq1[6].set_color(NV)
        eq1.move_to([RX, 1.7, 0])
        eq2 = MathTex(r"\dot\beta", r"=", r"\eta_u", font_size=60)
        eq2[0].set_color(BU)
        eq2[2].set_color(BU)
        eq2.move_to([RX, 0.45, 0])
        txt = ("Picture a gyro that does not turn at all, not even with the Earth. The true rate is zero, but the "
               "output is not. A widely used model adds two errors to the true rate. A bias, beta, and white noise, "
               "eta v. And the bias is not constant either. Its rate is another white noise, eta u.")
        with self.S(txt, cite="M&C §4.7, p. 141; §4.7.1, p. 143, Eq. (4.31); p. 144, Eq. (4.32)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(zero), FadeIn(lab_z), FadeIn(cap)], rt=1.0)
            self.play(Create(out), FadeIn(lab_o), run_time=1.8)
            self.at(t, T[2][0])
            self.play(Write(eq1), run_time=1.6)
            self.at(t, T[3][0])
            self.play(Create(bias), FadeIn(lab_b), Indicate(eq1[4], color=BU, scale_factor=1.2), run_time=1.6)
            self.play(Indicate(eq1[6], color=NV, scale_factor=1.2), run_time=1.0)
            self.at(t, T[4][0])
            self.play(Write(eq2), run_time=1.5)

        names = VGroup(Tex(r"$\sigma_v$: angle random walk", font_size=MS, color=NV),
                       MathTex(r"\mathrm{rad/s^{1/2}}", font_size=MS, color=NV),
                       Tex(r"$\sigma_u$: rate random walk", font_size=MS, color=BU),
                       MathTex(r"\mathrm{rad/s^{3/2}}", font_size=MS, color=BU)).arrange(DOWN, buff=0.22)
        names[2].shift(0.2 * DOWN)
        names[3].shift(0.2 * DOWN)
        self.fitw(names, RW - 0.2)
        names.move_to([RX, -1.6, 0])
        txt = ("Each noise has a name. Sigma v sets the angle random walk, in radians per root second. Sigma u sets "
               "the rate random walk, in radians per second to the three halves.")
        with self.S(txt, cite="Wheeler et al. 2022, §II, pp. 3–4; M&C Example 6.2, p. 261") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(names[0:2])], keep=[hd, out, bias, zero, lab_o, lab_b, lab_z, cap, eq1, eq2], rt=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(names[2:4]), run_time=0.9)

        # prediction: the angle error of integrated white noise
        ox, oy = CX0 + 0.5, 0.0
        ax = VGroup(ok(arrow2([ox, oy, 0], [CX1 - 0.3, oy, 0], NC, 5, 0.2)),
                    ok(arrow2([ox, -2.75, 0], [ox, 2.75, 0], NC, 5, 0.2)))
        tl = MathTex("t", font_size=MS, color=NC).move_to([CX1 - 0.35, oy - 0.45, 0])
        yl = Text("angle error", font_size=TS, color=NC).next_to([ox + 0.15, 2.5, 0], RIGHT, buff=0.1)
        q = Text("error ∝ t ?", font_size=TX, color=BU).move_to([1.5, 2.5, 0])
        txt = "Before I show it. Integrate the noise into an angle. Does the error grow in proportion to time?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(ax), FadeIn(tl), FadeIn(yl), FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        x1f = CX1 - 1.1
        ky = 1.8 / np.abs(SHOW1).max()
        runs, env, kx = self.fan(ox, x1f, oy, ky)
        sig_l = MathTex(r"\pm\,\sigma_v\sqrt{t}", font_size=MS, color=BU)
        sig_l.next_to([x1f + 0.1, oy + 1.8 + 0.08, 0], UP + LEFT, buff=0.05)
        xa, xb = ox + kx * 100, ox + kx * 400
        ba = ok(DoubleArrow([xa, oy - ky * S100, 0], [xa, oy + ky * S100, 0], buff=0, color=WHITE, stroke_width=6,
                            tip_length=0.18))
        bb = ok(DoubleArrow([xb, oy - ky * S400, 0], [xb, oy + ky * S400, 0], buff=0, color=WHITE, stroke_width=6,
                            tip_length=0.18))
        l100 = MathTex(r"t", font_size=MS).move_to([xa, -2.55, 0])
        l400 = MathTex(r"4t", font_size=MS).move_to([xb, -2.55, 0])
        res = MathTex(rf"4\times\ \text{{longer}}:\ \text{{spread}}\times {RATIO4:.1f}", font_size=MS, color=WHITE)
        self.fitw(res, 6.0)
        res.move_to([1.1, 2.5, 0])
        assert ox + kx * 400 <= x1f + 1e-9
        assert res.get_right()[0] < sig_l.get_left()[0] - 0.15 and sig_l.get_bottom()[1] > oy + 1.8
        assert tl.get_left()[0] > x1f + 0.3
        txt = ("Let's simulate two thousand gyros at rest, with white noise only. The angles spread out, but slower "
               "than time. The spread grows with the square root of time. Wait four times longer, and the spread only "
               "doubles.")
        with self.S(txt, cite="Wheeler et al. 2022, §III.A, p. 4, Eq. (7)") as t:
            T = self.sent_times(t, txt)
            self.swap([Create(runs)], keep=[hd, ax, tl, yl, q], rt=2.2)
            self.at(t, T[2][0])
            self.play(Create(env), FadeIn(sig_l), run_time=1.6)
            self.at(t, T[3][0])
            self.play(GrowFromCenter(ba), FadeIn(l100), run_time=0.9)
            self.play(GrowFromCenter(bb), FadeIn(l400), FadeOut(q), run_time=0.8)
            self.play(FadeIn(res), run_time=0.6)

        with self.S("White rate noise becomes a random walk in angle. Its spread grows like sigma v, times root t.",
                    cite="Wheeler et al. 2022, §III.A, p. 4, Eq. (7)", tone="key") as t:
            self.play(Indicate(sig_l, color=BU, scale_factor=1.2), run_time=1.5)

    # ==================================================================
    # 2 · A sample is an average
    # ==================================================================
    def ch_sample(self):
        hd = self.heading("2 · A sample is an average")
        x0, x1 = CX0 + 0.3, -0.3
        yc = 1.35
        kn = 0.38
        fine = trace(FINE, x0, x1, yc, kn, NV, 4, 0.9)
        assert kn * np.abs(FINE).max() < 1.3
        xs = np.linspace(x0, x1, 4)
        seps = VGroup(*[dashed([x, yc - 1.25, 0], [x, yc + 1.25, 0], NC, 4) for x in xs])
        bars = VGroup(*[ok(Line([xs[i] + 0.05, yc + kn * AVG2[i], 0], [xs[i + 1] - 0.05, yc + kn * AVG2[i], 0],
                                color=BU, stroke_width=9)) for i in range(3)])
        br = ok(BraceBetweenPoints([xs[0], yc - 1.3, 0], [xs[1], yc - 1.3, 0], direction=DOWN, color=NC))
        dtl = MathTex(r"\Delta t", font_size=MS, color=NC).next_to(br, DOWN, buff=0.08)
        delta = MathTex(r"E[\eta_v(t)\,\eta_v(s)] = \sigma_v^2\,\delta(t-s)", font_size=MS, color=NV)
        self.fitw(delta, RW - 0.2)
        delta.move_to([RX, 2.1, 0])
        dens = Tex(r"$\sigma_v^2$: a density, not a variance", font_size=MS, color=WHITE)
        self.fitw(dens, RW - 0.2)
        dens.move_to([RX, 1.2, 0])
        avg = VGroup(Text("one sample =", font_size=TS, color=BU),
                     Text("the average over Δt", font_size=TS, color=BU)).arrange(DOWN, buff=0.12).move_to([RX, -0.05, 0])
        txt = ("Here is a trap. Sigma v squared multiplies a Dirac delta. So it is a density, not a variance. A digital "
               "gyro does not report the rate at one instant. Each sample is roughly the average rate over one "
               "interval, delta t.")
        with self.S(txt, cite="NFBP §1.1.1, p. 2, Eq. (1.5); M&C §4.7.1, p. 144, Eqs. (4.32), (4.35)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), Create(fine), FadeIn(delta)], rt=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(dens), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(seps), FadeIn(br), FadeIn(dtl), run_time=1.0)
            self.at(t, T[4][0])
            self.play(LaggedStart(*[Create(b) for b in bars], lag_ratio=0.4), FadeIn(avg), run_time=1.8)

        # the bias over one interval
        yb = -1.85
        kb = 0.42
        walk = trace(WALK2 - WALK2[50], x0, x1, yb, kb, BU, 6)
        assert kb * np.abs(WALK2 - WALK2[50]).max() < 1.15
        xi, xj = x0 + (x1 - x0) * 50 / 149, x0 + (x1 - x0) * 100 / 149
        p_i = [xi, yb, 0]
        p_j = [xj, yb + kb * (WALK2[100] - WALK2[50]), 0]
        step = ok(arrow2([xj, yb, 0], p_j, DIFF, 6, 0.2))
        dots = VGroup(Dot(p_i, radius=0.09, color=DIFF), Dot(p_j, radius=0.09, color=DIFF))
        lb = MathTex(r"\beta", font_size=MT, color=BU).move_to([x0 + 0.35, yb + 0.85, 0])
        qs = VGroup(MathTex(r"\mathrm{std}(\text{average}) = \ ?", font_size=MS, color=BU),
                    MathTex(r"\mathrm{std}(\text{bias step}) = \ ?", font_size=MS, color=DIFF)).arrange(DOWN, buff=0.35)
        self.fitw(qs, RW - 0.2)
        qs.move_to([RX, -1.6, 0])
        txt = ("That raises two questions. How large is the spread of this average? And how far does the bias wander "
               "in one interval?")
        with self.S(txt, tone="question") as t:
            T = self.sent_times(t, txt, "question")
            self.swap([Create(walk), FadeIn(lb)], keep=[hd, fine, seps, bars, br, dtl, delta, dens, avg], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(qs[0]), Indicate(bars, color=BU, scale_factor=1.05), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(dots), GrowArrow(step), FadeIn(qs[1]), run_time=1.0)
        self.wait(PAUSE)

        hint = VGroup(MathTex(r"\text{one} \propto 1/\sqrt{\Delta t}", font_size=MS, color=WHITE),
                      MathTex(r"\text{one} \propto \sqrt{\Delta t}", font_size=MS, color=WHITE),
                      Text("which is which?", font_size=TX, color=BU)).arrange(DOWN, buff=0.3)
        self.fitw(hint, RW - 0.2)
        hint.move_to([RX, 0.55, 0])
        txt = ("One spread scales like one over the square root of delta t. The other scales like the square root of "
               "delta t. Get them wrong, and "
               "your simulated gyro changes with the sample rate. Answer both before you write your simulator.")
        with self.S(txt, cite="M&C §4.7.1, pp. 144–147") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hint[0])], keep=[hd, fine, seps, bars, br, dtl, walk, lb, dots, step, qs], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(hint[1]), run_time=0.9)
            self.at(t, T[3][0])
            self.play(FadeIn(hint[2]), run_time=0.9)

        mc = VGroup(Text("then read §4.7.1 in", font_size=TS, color=NC),
                    Text("Markley and Crassidis", font_size=TS, color=NC)).arrange(DOWN, buff=0.12)
        self.fitw(mc, RW - 0.2)
        mc.move_to([RX, 2.2, 0])
        txt = ("Then read the gyro section of Markley and Crassidis. It derives the full discrete model, a little "
               "richer than the notebook's simple form.")
        with self.S(txt, cite="M&C §4.7.1, pp. 144–147, Eqs. (4.53)–(4.54)") as t:
            self.swap([FadeIn(mc)], keep=[hd, fine, seps, bars, br, dtl, walk, lb, dots, step, qs, hint], rt=1.0)

    # ==================================================================
    # 3 · Allan variance
    # ==================================================================
    def ch_allan(self):
        hd = self.heading("3 · Allan variance")
        x0, x1, yc = CX0 + 0.3, CX1 - 0.3, 0.6
        out, bias, zero = self.gyro_trace(x0, x1, yc, k=0.3, step=20)
        cap = Text("6 h, no rotation · one sample per second", font_size=TS, color=NC).move_to([0, -2.4, 0])
        txt = ("How do you measure sigma v and sigma u? Keep the gyro free of any rotation, and record it for hours. Here are six "
               "simulated hours, one sample per second.")
        with self.S(txt, cite="Wheeler et al. 2022, §II, p. 3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd)], rt=0.8)
            self.at(t, T[1][0])
            self.play(Create(out), run_time=2.0)
            self.at(t, T[2][0])
            self.play(FadeIn(cap), run_time=0.8)

        # the excerpt: 40 samples, clusters of m = 8
        n = len(EX)
        ex0, ex1, eyc, ek = -6.0, 6.0, 1.25, 0.54
        off = EX.mean()
        xs = np.linspace(ex0, ex1, n)
        dx = xs[1] - xs[0]
        pts = VGroup(*[ok(Dot([x, eyc + ek * (v - off) * 1e6, 0], radius=0.07, color=NV)) for x, v in zip(xs, EX)])
        line = polyline([[x, eyc + ek * (v - off) * 1e6, 0] for x, v in zip(xs, EX)], NV, 4, 0.6)
        assert ek * np.abs(EX - off).max() * 1e6 < 1.45
        bx = [ex0 - dx / 2 + i * MEX * dx for i in range(6)]
        seps = VGroup(*[dashed([x, eyc - 1.45, 0], [x, eyc + 1.45, 0], NC, 4) for x in bx])
        means = VGroup(*[ok(Line([bx[i] + 0.06, eyc + ek * (EXM[i] - off) * 1e6, 0],
                                 [bx[i + 1] - 0.06, eyc + ek * (EXM[i] - off) * 1e6, 0], color=BU, stroke_width=9))
                         for i in range(5)])
        diffs = VGroup(*[ok(arrow2([bx[i + 1] + 0.2, eyc + ek * (EXM[i] - off) * 1e6, 0],
                                   [bx[i + 1] + 0.2, eyc + ek * (EXM[i + 1] - off) * 1e6, 0], DIFF, 7, 0.18))
                         for i in range(4)])
        assert ek * np.abs(np.diff(EXM)).min() * 1e6 > 0.5
        br = ok(BraceBetweenPoints([bx[0], eyc - 1.5, 0], [bx[1], eyc - 1.5, 0], direction=DOWN, color=NC))
        taul = MathTex(r"\tau = m\,\Delta t", font_size=MS, color=NC).next_to(br, DOWN, buff=0.08)
        av = MathTex(r"\sigma^2(\tau) = \tfrac12\,E\big[(\bar y_{k+m} - \bar y_k)^2\big]", font_size=MT, color=WHITE)
        av.move_to([1.6, -1.25, 0])
        self.fitw(av, 8.2)
        assert av.get_left()[0] > taul.get_right()[0] + 0.2
        txt = ("Cut the record into clusters of m samples. Each cluster lasts tau, which is m times delta t. Take the "
               "mean of each cluster. The Allan variance is one half the mean square difference between neighboring "
               "means.")
        with self.S(txt, cite="Malkin 2016, §2, p. 5, Eq. (6)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(pts), FadeIn(line)], keep=[hd], rt=1.0)
            self.play(FadeIn(seps), run_time=0.8)
            self.at(t, T[1][0])
            self.play(GrowFromCenter(br), FadeIn(taul), run_time=1.0)
            self.at(t, T[2][0])
            self.play(LaggedStart(*[Create(m_) for m_ in means], lag_ratio=0.3), run_time=1.6)
            self.at(t, T[3][0])
            self.play(LaggedStart(*[GrowArrow(d_) for d_ in diffs], lag_ratio=0.3), run_time=1.4)
            self.play(Write(av), run_time=1.6)

        pl = VGroup(Text("how much the average changes", font_size=TX, color=WHITE),
                    Text("from one block of time to the next", font_size=TX, color=WHITE)).arrange(DOWN, buff=0.12)
        self.fitw(pl, CX1 - CX0 - 1.0)
        pl.move_to([0, -2.45, 0])
        txt = ("In plain words, it asks how much the average changes from one block of time to the next. Repeat this for "
               "many cluster lengths, and you get a curve. Its square root is the Allan deviation, in the units of the "
               "rate.")
        with self.S(txt, cite="Wheeler et al. 2022, §II, p. 3", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(FadeIn(pl), Indicate(diffs, color=DIFF, scale_factor=1.1), run_time=1.5)

        # overlapping clusters: a pair of neighbouring clusters slides by one sample
        def pair(k):
            r1 = ok(Rectangle(width=MEX * dx, height=2.9, stroke_color=BU, stroke_width=5).move_to(
                [ex0 - dx / 2 + (k + MEX / 2) * dx, eyc, 0]))
            r2 = ok(Rectangle(width=MEX * dx, height=2.9, stroke_color=DIFF, stroke_width=5).move_to(
                [ex0 - dx / 2 + (k + 1.5 * MEX) * dx, eyc, 0]))
            return VGroup(r1, r2)
        pr = pair(0)
        every = Text("start at every sample k", font_size=TX, color=BU).move_to([0, -2.45, 0])
        txt = "The overlapping estimator starts a cluster at every sample, not only at multiples of m."
        with self.S(txt, cite="Wheeler et al. 2022, §II, p. 3, Eq. (4)") as t:
            self.swap([FadeIn(pr), FadeIn(every)], keep=[hd, pts, line, av], rt=1.0)
            for k in range(1, 4):
                self.play(Transform(pr, pair(k)), run_time=0.9)

        # counting question
        q = VGroup(Text("6 h of data · clusters of 1 h", font_size=TX, color=WHITE),
                   Text("how many differences?", font_size=TX, color=BU)).arrange(DOWN, buff=0.2).move_to([0, 1.6, 0])
        txt = ("Here is a question for you. Six hours of data, clusters of one hour. How many differences does each "
               "method give?")
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        bx0, bx1, by = -5.2, 5.2, -0.1
        bw = (bx1 - bx0) / 6
        blocks = VGroup(*[ok(Rectangle(width=bw - 0.08, height=0.6, stroke_color=BU, stroke_width=5, fill_color=BU,
                                       fill_opacity=0.15).move_to([bx0 + bw * (i + 0.5), by, 0])) for i in range(6)])
        marks = VGroup(*[ok(Line([bx0 + bw * (i + 1), by - 0.45, 0], [bx0 + bw * (i + 1), by + 0.45, 0], color=DIFF,
                                 stroke_width=7)) for i in range(5)])
        c1 = MathTex(rf"\text{{back to back}}:\ N/m - 1 = {N_B2B}", font_size=MS, color=WHITE).move_to([0, -1.1, 0])
        c2 = MathTex(rf"\text{{every start}}:\ N - 2m + 1 = {N_OVL // 1000}\,{N_OVL % 1000:03d}", font_size=MS,
                     color=BU).move_to([0, -2.1, 0])
        self.fitw(c2, CX1 - CX0 - 0.6)
        txt = ("Let's count. Back to back clusters give only five differences. Starting at every sample gives fourteen "
               "thousand four hundred and one.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(blocks), run_time=0.8)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[Create(m_) for m_ in marks], lag_ratio=0.25), FadeIn(c1), run_time=1.4)
            self.at(t, T[2][0])
            self.play(FadeIn(c2), run_time=1.0)

        with self.S("The Allan variance compares neighboring cluster means. The overlapping estimator uses every "
                    "start index.", cite="Malkin 2016, §2, p. 5, Eq. (6); Wheeler et al. 2022, §II, p. 3, Eq. (4)",
                    tone="key") as t:
            self.play(Indicate(c2, color=BU, scale_factor=1.06), run_time=1.5)

    # ==================================================================
    # 4 · Reading the Allan plot
    # ==================================================================
    def ch_read(self):
        hd = self.heading("4 · Reading the Allan plot")
        axes, dots, curve, P = self.allan_axes()
        txt = "Let's compute the Allan deviation of our six hour record, on a log log plot."
        with self.S(txt) as t:
            self.swap([FadeIn(hd), FadeIn(axes)], rt=1.0)
            self.play(LaggedStart(*[FadeIn(d_) for d_ in dots[:I_LEFT]], lag_ratio=0.2), run_time=1.8)

        l_end = 2.0
        wline = ok(DashedLine(P(1, SV), P(10 ** l_end, SV / 10 ** (l_end / 2)), color=NV, stroke_width=6,
                              dash_length=0.15))
        wl = Text("slope −1/2", font_size=TX, color=NV).move_to([-2.2, 0.55, 0])
        mark = Dot(P(1, SIG1), radius=0.12, color=BU)
        rd = VGroup(MathTex(rf"\sigma(1\,\mathrm{{s}}) = {SIG1 * 1e6:.2f}\ \mu\mathrm{{rad/s}}", font_size=MS, color=BU),
                    MathTex(rf"N = \sigma_v = {SV * 1e6:.2f}\ \mu\mathrm{{rad/s^{{1/2}}}}", font_size=MS, color=WHITE)
                    ).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        rd.move_to([2.3, 1.7, 0])
        assert all(P(tt, s)[1] < rd.get_bottom()[1] - 0.15 for tt, s in zip(TAU6, AD6))
        txt = ("On the left, white noise dominates. The curve falls with a slope of minus one half. Its value at tau of "
               "one second gives the angle random walk N, which is sigma v. Our curve reads almost exactly the value we "
               "put in.")
        with self.S(txt, cite="Wheeler et al. 2022, §II, p. 4; Malkin 2016, §2, p. 5, Eq. (7)") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(Create(wline), FadeIn(wl), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(mark, scale=1.5), FadeIn(rd[0]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(rd[1]), run_time=1.0)

        q = Text("long τ: still falling?", font_size=TX, color=BU).move_to([1.8, 2.56, 0])
        with self.S("Before I show it. At long tau, does the curve keep falling?", tone="question") as t:
            self.play(FadeOut(rd[0]), FadeIn(q), run_time=0.8)
        self.wait(PAUSE)

        x_a, x_b = 2.6, 3.3
        y_curve = np.interp(x_a, np.log10(TAU6), np.log10(AD6 / 1e-6))
        p0 = P(10 ** x_a, 10 ** (y_curve + 0.3) * 1e-6)
        w_, h_ = 2.75 * (x_b - x_a), 2.75 * (x_b - x_a) / 2
        tri = VGroup(ok(Line(p0, p0 + np.array([0, h_, 0]), color=BU, stroke_width=5)),
                     ok(Line(p0 + np.array([0, h_, 0]), p0 + np.array([w_, h_, 0]), color=BU, stroke_width=5)),
                     ok(Line(p0, p0 + np.array([w_, h_, 0]), color=BU, stroke_width=6)))
        assert tri.get_top()[1] < rd.get_bottom()[1] - 0.2
        assert p0[1] + h_ > P(10 ** x_b, 10 ** np.interp(x_b, np.log10(TAU6), np.log10(AD6 / 1e-6)) * 1e-6)[1] + 0.2
        tl = Text("slope +1/2", font_size=TX, color=BU).next_to(tri, LEFT, buff=0.2)
        k4 = Tex(r"$K = \sigma_u$: where to read it? $\to$ D4", font_size=MS, color=BU)
        self.fitw(k4, 7.0)
        k4.move_to([1.8, 2.56, 0])
        assert k4.get_bottom()[1] > rd.get_top()[1] + 0.03 and k4.get_top()[1] < CY1
        txt = ("No. It turns, and rises with a slope of plus one half. That is the rate random walk, the wandering "
               "bias. Its coefficient K is sigma u. Where to read it, you find out in derivation D four.")
        with self.S(txt, cite="Wheeler et al. 2022, §II, p. 4") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(q), LaggedStart(*[FadeIn(d_) for d_ in dots[I_LEFT:]], lag_ratio=0.15), run_time=2.0)
            self.at(t, T[1][0])
            self.play(Create(tri), FadeIn(tl), run_time=1.4)
            self.at(t, T[2][0])
            self.play(FadeIn(k4), run_time=1.0)
        assert tl.get_left()[0] > wl.get_right()[0] + 0.3 and tl.get_bottom()[1] > P(TAU6[I_MIN], AD6[I_MIN])[1] + 0.5

        # flicker: a sketch of the three slopes
        sx0, sy0, u = -5.2, -1.4, 1.6
        seg1 = polyline([[sx0, sy0 + 2 * u * 0.5, 0], [sx0 + 2 * u, sy0, 0]], NV, 7)
        seg2 = polyline([[sx0 + 2 * u, sy0, 0], [sx0 + 4 * u, sy0, 0]], NC, 7)
        seg3 = polyline([[sx0 + 4 * u, sy0, 0], [sx0 + 6 * u, sy0 + 2 * u * 0.5, 0]], BU, 7)
        ls = VGroup(Text("white: −1/2", font_size=TX, color=NV).next_to(seg1, UP, buff=0.1).shift(0.4 * RIGHT),
                    Text("flicker: 0", font_size=TX, color=WHITE).next_to(seg2, UP, buff=0.25),
                    Text("rate random walk: +1/2", font_size=TX, color=BU).next_to(seg3, UP, buff=0.1).shift(0.7 * LEFT))
        sk = Text("sketch · log-log", font_size=TS, color=NC).move_to([0, 2.3, 0])
        notin = Text("flicker: not in this lesson's gyro model", font_size=TX, color=DIFF).move_to([0, -2.4, 0])
        self.fitw(notin, CX1 - CX0 - 0.6)
        txt = ("Malkin's review adds a third type, flicker noise. Its Allan curve is flat, with a slope of zero. The "
               "gyro model of this lesson does not contain it.")
        with self.S(txt, cite="Malkin 2016, §2, p. 5, Eq. (7), Fig. 4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(sk), Create(seg1), Create(seg3), FadeIn(ls[0]), FadeIn(ls[2])], keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(Create(seg2), FadeIn(ls[1]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(notin), run_time=1.0)

        flow = VGroup(chip("Allan plot", NV, w=3.3), chip("starting values", WHITE, w=3.8),
                      chip("tune with data", BU, w=3.9)).arrange(RIGHT, buff=0.75)
        self.fitw(flow, CX1 - CX0 - 0.4)
        flow.move_to([0, 0.4, 0])
        arr = VGroup(ok(arrow2(flow[0].get_right() + 0.08 * RIGHT, flow[1].get_left() - 0.08 * RIGHT, NC, 6, 0.2)),
                     ok(arrow2(flow[1].get_right() + 0.08 * RIGHT, flow[2].get_left() - 0.08 * RIGHT, NC, 6, 0.2)))
        txt = ("These numbers are only a starting point for your filter. In practice, you then tune the process noise "
               "with real measured data.")
        with self.S(txt, cite="M&C §12.3.7.4, p. 469") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(flow[0]), FadeIn(flow[1]), GrowArrow(arr[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(arr[1]), FadeIn(flow[2]), run_time=1.0)

        # quick check on the plot
        axes2, dots2, curve2, P2 = self.allan_axes()
        qq = Text("rising, slope +1/2: which noise?", font_size=TX, color=BU)
        self.fitw(qq, 8.4)
        qq.move_to([0.9, 2.4, 0])
        with self.S("Time for a quick check. A curve rises with a slope of plus one half. Which noise is that?",
                    tone="question") as t:
            self.swap([FadeIn(axes2), FadeIn(dots2), FadeIn(qq)], keep=[hd], rt=1.0)
        self.wait(QPAUSE)
        right = [d_ for d_, tt in zip(dots2, TAU6) if tt >= TAU6[I_MIN]]
        ans = VGroup(Text("the wandering bias", font_size=TX, color=BU),
                     Text("(rate random walk)", font_size=TX, color=BU)).arrange(DOWN, buff=0.12)
        self.fitw(ans, 6.4)
        ans.move_to([2.4, 1.5, 0])
        assert ans.get_top()[1] < qq.get_bottom()[1] - 0.1
        with self.S("The wandering bias, the rate random walk. White noise falls, with a slope of minus one half.",
                    cite="Wheeler et al. 2022, §II, p. 4", tone="key") as t:
            T = self.sent_times(t, "The wandering bias, the rate random walk. White noise falls, with a slope of "
                                   "minus one half.", "key")
            self.play(*[d_.animate.set_color(BU).scale(1.4) for d_ in right], FadeIn(ans), run_time=1.2)
            self.at(t, T[1][0])
            left = [d_ for d_, tt in zip(dots2, TAU6) if tt <= 20]
            self.play(*[d_.animate.set_color(NV).scale(1.4) for d_ in left], run_time=1.0)

    # ==================================================================
    # 5 · Gravity knows down, not north
    # ==================================================================
    def ch_gravity(self):
        hd = self.heading("5 · Gravity knows down, not north")
        eq = MathTex(r"\mathbf f_B", r"=", r"A_{BN}", r"(\mathbf a_N - \mathbf g_N)", font_size=60)
        eq[0].set_color(FC)
        eq.move_to([0, 1.7, 0])
        sf = Text("specific force, in body axes", font_size=TX, color=FC).move_to([0, 0.6, 0])
        txt = ("An accelerometer does not measure acceleration. It measures specific force, the acceleration minus "
               "gravity, in body axes.")
        with self.S(txt, cite="Solà 2017, §5.3.1, p. 55, Eq. (231)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd)], rt=0.8)
            self.at(t, T[1][0])
            self.play(Write(eq), run_time=1.6)
            self.play(FadeIn(sf), run_time=0.8)

        c = np.array([LX, -0.5, 0])
        floor = ok(Line([CX0 + 0.3, c[1] - 0.6, 0], [-0.6, c[1] - 0.6, 0], color=NC, stroke_width=5))
        dr = drone_side(c)
        g_ar = ok(arrow2(c + np.array([-0.35, -0.05, 0]), c + np.array([-0.35, -2.0, 0]), DIFF, 8, 0.26))
        f_ar = ok(arrow2(c + np.array([0.35, 0.05, 0]), c + np.array([0.35, 2.0, 0]), FC, 8, 0.26))
        g_l = MathTex(r"\mathbf g", font_size=MT, color=DIFF).next_to(g_ar.get_end(), LEFT, buff=0.2)
        f_l = MathTex(r"\mathbf f", font_size=MT, color=FC).next_to(f_ar.get_end(), RIGHT, buff=0.2)
        frames = VGroup(Text("N: north, east, down", font_size=TS, color=NC),
                        Text("B: front, right, down", font_size=TS, color=WHITE)).arrange(DOWN, buff=0.15,
                                                                                            aligned_edge=LEFT)
        frames.move_to([RX, 2.15, 0])
        gN = VGroup(MathTex(r"\mathbf g_N =", font_size=MS, color=DIFF), col_vector([0, 0, G0], 2, font_size=MS))
        gN.arrange(RIGHT, buff=0.2).move_to([RX, 0.5, 0])
        fB = VGroup(MathTex(r"\mathbf f_B =", font_size=MS, color=FC), col_vector(F_LEVEL, 2, font_size=MS))
        fB.arrange(RIGHT, buff=0.2).move_to([RX, -1.3, 0])
        fB.align_to(gN, LEFT)
        push = Text("the floor pushes up", font_size=TS, color=FC).move_to([RX, -2.65, 0])
        assert gN.get_bottom()[1] > fB.get_top()[1] + 0.1 and fB.get_bottom()[1] > push.get_top()[1] + 0.1
        txt = ("Take a drone. N points north, east and down. B points front, right and down. Gravity in N is plus g, "
               "along down. At rest and level, the sensor reads minus g on its third axis. It feels the floor push up.")
        with self.S(txt, cite="Solà 2017, §5.3.1, p. 55, Eq. (231)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(floor), FadeIn(dr)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(frames[0]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(frames[1]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(GrowArrow(g_ar), FadeIn(g_l), FadeIn(gN), run_time=1.2)
            self.at(t, T[4][0])
            self.play(FadeIn(fB), run_time=1.0)
            self.at(t, T[5][0])
            self.play(GrowArrow(f_ar), FadeIn(f_l), FadeIn(push), run_time=1.2)

        # yaw by a quarter turn (top view)
        ct = np.array([LX, -0.3, 0])
        top = drone_top(ct)
        gin = into_screen(ct + np.array([1.9, 1.75, 0]))
        gin_l = Text("g: into the screen", font_size=TS, color=DIFF).next_to(gin, LEFT, buff=0.2)
        view = Text("seen from above", font_size=TS, color=NC).move_to([LX, -2.6, 0])
        fB0 = VGroup(Text("yaw 0°", font_size=TS, color=NC), col_vector(F_LEVEL, 2, font_size=MS, color=FC)
                     ).arrange(DOWN, buff=0.2).move_to([RX - 1.4, 0.1, 0])
        fB9 = VGroup(Text("yaw 90°", font_size=TS, color=NC), col_vector(F_YAW, 2, font_size=MS, color=FC)
                     ).arrange(DOWN, buff=0.2).move_to([RX + 1.4, 0.1, 0])
        fBl = MathTex(r"\mathbf f_B", font_size=MT, color=FC).move_to([RX, 1.6, 0])
        q = Text("yaw 90°: what changes?", font_size=TX, color=BU).move_to([RX, -2.3, 0])
        self.fitw(q, RW - 0.2)
        with self.S("Before I show it. Yaw the drone by a quarter turn. What changes in the reading?",
                    tone="question") as t:
            self.swap([FadeIn(top), FadeIn(gin), FadeIn(gin_l), FadeIn(view), FadeIn(fBl), FadeIn(fB0), FadeIn(q)],
                      keep=[hd], rt=1.0)
        self.wait(PAUSE)

        same = Text("the same: rotation about g", font_size=TX, color=FC).move_to([RX, -2.3, 0])
        self.fitw(same, RW - 0.2)
        txt = ("Nothing. Let's compute it. The reading stays exactly the same. A unit vector holds only two pieces of "
               "attitude information, and a turn about the vector leaves it unchanged.")
        with self.S(txt, cite="M&C §5.1, p. 184") as t:
            T = self.sent_times(t, txt)
            self.play(Rotate(top, angle=PI / 2, about_point=ct), FadeOut(q), run_time=2.0)
            self.at(t, T[2][0])
            self.play(FadeIn(fB9), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(same), run_time=1.0)

        key = VGroup(Text("roll and pitch: yes", font_size=TX, color=FC),
                     Text("yaw: no", font_size=TX, color=DIFF)).arrange(RIGHT, buff=0.8).move_to([0, 2.42, 0])
        with self.S("Gravity fixes roll and pitch, but not yaw.", cite="M&C §5.1, p. 184", tone="key") as t:
            self.swap([FadeIn(key)], keep=[hd, top, gin, gin_l, view, fBl, fB0, fB9, same], rt=0.6)

        # accelerating: the size of f is no longer g
        o = np.array([-4.2, -1.9, 0])
        ks = 0.27
        mg = ok(arrow2(o, o + ks * np.array([0, G0, 0]), FC, 6, 0.22).set_opacity(0.5))
        aa = ok(arrow2(o + ks * np.array([0, G0, 0]), o + ks * np.array([A_ACC[0], G0, 0]), WHITE, 7, 0.22))
        ff = ok(arrow2(o, o + ks * np.array([A_ACC[0], G0, 0]), FC, 8, 0.26))
        lmg = MathTex(r"-\mathbf g", font_size=MS, color=FC).next_to(mg, LEFT, buff=0.15)
        laa = MathTex(r"\mathbf a", font_size=MS, color=WHITE).next_to(aa, UP, buff=0.12)
        lff = MathTex(r"\mathbf f", font_size=MS, color=FC).move_to(o + ks * np.array([A_ACC[0], G0, 0]) * 0.5 +
                                                                    np.array([0.55, -0.2, 0]))
        val = VGroup(MathTex(rf"|\mathbf f| = |\mathbf a - \mathbf g| = {F_ACC:.2f}\ \mathrm{{m/s^2}}", font_size=MS,
                             color=FC),
                     MathTex(rf"g = {G0:.2f}\ \mathrm{{m/s^2}}", font_size=MS, color=WHITE),
                     Text("filters treat the extra part as noise", font_size=TS, color=NC),
                     Text("course: check |f| ≈ g, else trust it less", font_size=TS, color=BU)
                     ).arrange(DOWN, buff=0.3)
        self.fitw(val, 8.2)
        val.move_to([1.9, 0.0, 0])
        txt = ("When the drone accelerates, the reading is no longer pure gravity. Low cost attitude filters treat that "
               "extra acceleration as noise. In this course, you check that the size of f is close to g, and you trust "
               "it less when it is not.")
        with self.S(txt, cite="De Silva & Mann 2016, §2.1, p. 3") as t:
            T = self.sent_times(t, txt)
            self.swap([GrowArrow(mg), FadeIn(lmg), GrowArrow(aa), FadeIn(laa)], keep=[hd], rt=1.0)
            self.play(GrowArrow(ff), FadeIn(lff), FadeIn(val[0]), FadeIn(val[1]), run_time=1.4)
            self.at(t, T[1][0])
            self.play(FadeIn(val[2]), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(val[3]), run_time=0.9)

        # magnetometer
        meq = MathTex(r"\mathbf m_B", r"=", r"A_{BN}\,\mathbf m_N", r"+", r"\mathbf b_{hi}", r"+", r"\text{noise}",
                      font_size=60)
        meq[0].set_color(NV)
        meq[4].set_color(DIFF)
        meq.move_to([0, 1.8, 0])
        l1 = Text("Earth's field (from a model)", font_size=TS, color=WHITE)
        l1.move_to([meq[2].get_center()[0], 0.95, 0])
        l2 = Text("the vehicle's own field", font_size=TS, color=DIFF)
        l2.move_to([meq[4].get_center()[0] + 0.6, 0.4, 0])
        assert l1.get_left()[0] > CX0 and l2.get_right()[0] < CX1 and l2.get_top()[1] < l1.get_bottom()[1] - 0.08
        md = drone_top(np.array([-3.6, -1.5, 0]), r=0.95, motor=DIFF)
        notes = VGroup(Text("magnetic parts, motor currents", font_size=TS, color=DIFF),
                       Text("compensate it first", font_size=TS, color=WHITE),
                       Text("indoors: trust it less", font_size=TS, color=NC)).arrange(DOWN, buff=0.25,
                                                                                    aligned_edge=LEFT)
        notes.move_to([2.4, -1.5, 0])
        txt = ("For yaw, add a magnetometer. It measures the ambient field plus the vehicle's own fields, from magnetic "
               "parts and current loops such as motors. Compensate that offset first. Indoors, filters trust the "
               "magnetometer less.")
        with self.S(txt, cite="M&C §4.5, pp. 135–136; De Silva & Mann 2016, §2.1, p. 3") as t:
            T = self.sent_times(t, txt)
            self.swap([Write(meq)], keep=[hd], rt=1.2)
            self.play(FadeIn(l1), run_time=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(l2), FadeIn(md), FadeIn(notes[0]), Indicate(meq[4], color=DIFF, scale_factor=1.2),
                      run_time=1.4)
            self.at(t, T[2][0])
            self.play(FadeIn(notes[1]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(notes[2]), run_time=0.8)

    # ==================================================================
    # 6 · The star tracker
    # ==================================================================
    def ch_tracker(self):
        hd = self.heading("6 · The star tracker")
        c = np.array([-4.2, 0.2, 0])
        body = ok(Rectangle(width=1.6, height=1.1, stroke_color=WHITE, stroke_width=5, fill_color="#2a3b55",
                            fill_opacity=1).move_to(c))
        lens = ok(Polygon(c + np.array([0.8, 0.35, 0]), c + np.array([1.3, 0.55, 0]), c + np.array([1.3, -0.55, 0]),
                          c + np.array([0.8, -0.35, 0]), color=WHITE, stroke_width=5))
        bs = ok(arrow2(c + np.array([1.3, 0, 0]), c + np.array([3.6, 0, 0]), BU, 7, 0.26))
        bsl = Text("boresight", font_size=TS, color=BU).next_to(bs, UP, buff=0.15)
        stars = VGroup(*[Star(n=5, outer_radius=0.13, color=WHITE, fill_opacity=1, stroke_width=4).move_to(p)
                         for p in ([-1.3, 1.9, 0], [-1.1, 1.2, 0], [-1.1, -1.4, 0], [-0.4, 2.3, 0])])
        for s_ in stars:
            s_.audit_ok = True
        cat = Text("matches stars with a catalog", font_size=TS, color=NC).move_to([2.9, 1.3, 0])
        full = VGroup(Text("output: the full attitude,", font_size=TS, color=WHITE),
                      Text("a quaternion", font_size=TS, color=WHITE)).arrange(DOWN, buff=0.1).move_to([2.9, 0.4, 0])
        self.fitw(full, RW - 0.4)
        txt = ("A star tracker is a digital camera. It matches the stars it sees with a catalog, and gives the full "
               "attitude, as a quaternion.")
        with self.S(txt, cite="M&C §4.2.1, p. 125; §6.2.1, p. 242") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(body), FadeIn(lens), GrowArrow(bs), FadeIn(bsl)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(stars), FadeIn(cat), run_time=1.0)
            self.play(FadeIn(full), run_time=0.9)

        qeq = MathTex(r"q_{meas}", r"=", r"\delta q(\delta\boldsymbol\theta)", r"\otimes", r"q_{true}", font_size=MT)
        qeq[2].set_color(DIFF)
        qeq.move_to([2.6, -0.9, 0])
        self.fitw(qeq, 7.2)
        left = Text("on the left: error in body axes", font_size=TS, color=DIFF).move_to([2.6, -2.1, 0])
        self.fitw(left, 7.2)
        txt = ("Model its error as a small rotation, delta theta, on the left of the true quaternion. On the left means "
               "the error lives in body axes, the tracker's own axes.")
        with self.S(txt, cite="M&C §6.1.3, p. 239, Eq. (6.11); §6.2.1, p. 242, Eq. (6.21)") as t:
            T = self.sent_times(t, txt)
            self.play(Write(qeq), run_time=1.6)
            self.at(t, T[1][0])
            self.play(FadeIn(left), Indicate(qeq[2], color=DIFF, scale_factor=1.15), run_time=1.3)

        # the view down the boresight
        fc = np.array([-3.4, -0.2, 0])
        half = 2.3
        fov = ok(Square(side_length=2 * half, color=WHITE, stroke_width=5).move_to(fc))
        cross = VGroup(ok(Line(fc + 0.25 * LEFT, fc + 0.25 * RIGHT, color=BU, stroke_width=5)),
                       ok(Line(fc + 0.25 * DOWN, fc + 0.25 * UP, color=BU, stroke_width=5)))
        sts = VGroup(*[Star(n=5, outer_radius=0.14, color=WHITE, fill_opacity=1, stroke_width=4)
                       .move_to(fc + half * 0.92 * np.array([p[0], p[1], 0])) for p in STARS])
        for s_ in sts:
            s_.audit_ok = True
        down = Text("looking down the boresight", font_size=TS, color=NC).move_to([fc[0], 2.5, 0])
        q = Text("worst about which axis?", font_size=TX, color=BU).move_to([2.9, 0.6, 0])
        with self.S("Before I show it. About which axis is the tracker worst?", tone="question") as t:
            self.swap([FadeIn(fov), FadeIn(cross), FadeIn(sts), FadeIn(down), FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        tilt = Text("tilt: every star moves alike", font_size=TS, color=NV).move_to([2.9, 1.6, 0])
        roll = Text("roll: stars near the centre", font_size=TS, color=DIFF)
        roll2 = Text("barely move", font_size=TS, color=DIFF)
        rl = VGroup(roll, roll2).arrange(DOWN, buff=0.1).move_to([2.9, 0.35, 0])
        lever = Text("roll needs a lever arm", font_size=TX, color=WHITE).move_to([2.9, -0.9, 0])
        arcs = VGroup(*[ok(Arc(radius=np.linalg.norm(p) * half * 0.92, start_angle=np.arctan2(p[1], p[0]),
                               angle=14 * D2R, arc_center=fc, color=DIFF, stroke_width=5)) for p in STARS])
        txt = ("About its boresight, the camera's line of sight. Tilt the camera, and every star moves the same way. "
               "Roll it about the boresight, and the stars near the center barely move. Roll needs a lever arm between "
               "the stars.")
        with self.S(txt, cite="M&C §4.2.1, p. 125; §4.2.3, p. 128") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(q), Indicate(cross, color=BU, scale_factor=1.6), run_time=1.0)
            self.at(t, T[1][0])
            self.play(sts.animate.shift(0.35 * RIGHT), FadeIn(tilt), run_time=1.0)
            self.play(sts.animate.shift(0.35 * LEFT), run_time=0.8)
            self.at(t, T[2][0])
            self.play(Rotate(sts, angle=14 * D2R, about_point=fc), Create(arcs), FadeIn(rl), run_time=1.6)
            self.at(t, T[3][0])
            self.play(FadeIn(lever), run_time=0.9)

        nums = VGroup(Text("10° × 10° field of view", font_size=TS, color=WHITE),
                      MathTex(rf"\beta_{{RMS}} = \frac{{2\beta_{{max}}}}{{\sqrt6}} \approx {B_RMS / D2R:.1f}^\circ",
                              font_size=MS, color=WHITE),
                      MathTex(rf"\frac{{\Delta\theta_{{roll}}}}{{\Delta\theta_{{cross}}}} = "
                              rf"\frac{{1}}{{\beta_{{RMS}}}} \approx {ROLL_X:.0f}", font_size=MS, color=DIFF)
                      ).arrange(DOWN, buff=0.35)
        self.fitw(nums, RW - 0.4)
        nums.move_to([2.9, -0.3, 0])
        txt = ("So roll is worse, by one over the RMS star distance from the boresight, in radians. Let's compute it for "
               "a ten by ten degree field of view. The RMS distance is about four degrees, so roll is about fourteen "
               "times worse.")
        with self.S(txt, cite="M&C §4.2.3, p. 128, Eqs. (4.6)–(4.8)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(nums[2])], keep=[hd, fov, cross, sts, down, arcs], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(nums[0]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(nums[1]), run_time=1.0)
            self.play(Indicate(nums[2], color=DIFF, scale_factor=1.1), run_time=1.2)

        cov = VGroup(MathTex(r"P_{\delta\theta} = \mathrm{diag}(\sigma_1^2,\ \sigma_2^2,\ \sigma_3^2)", font_size=MS,
                             color=WHITE),
                     Tex(r"in body axes $\cdot$ $\sigma_3$ (boresight) largest", font_size=MS, color=DIFF)
                     ).arrange(DOWN, buff=0.3)
        self.fitw(cov, CX1 - CX0 - 0.6)
        cov.move_to([0, -0.2, 0])
        with self.S("So give the tracker a diagonal covariance in body axes, with the largest entry about the "
                    "boresight.", cite="M&C §6.1.3, p. 239; §4.2.1, p. 125", tone="key") as t:
            self.swap([FadeIn(cov)], keep=[hd], rt=1.0)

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
        # 1: the gyro output and its bias
        c = mid(0)
        o, b, z = self.gyro_trace(c[0] - 1.9, c[0] + 1.9, c[1], k=0.12, step=40)
        out.append(VGroup(VGroup(o, b), cap(0, MathTex(r"\tilde\omega = \omega + \beta + \eta_v", font_size=MS))))
        # 2: the angle fan
        c = mid(1)
        runs, env, _ = self.fan(c[0] - 1.9, c[0] + 1.9, c[1], 0.85 / np.abs(SHOW1[:14]).max(), n=14)
        out.append(VGroup(VGroup(runs, env), cap(1, Text("spread ∝ √t", font_size=TS))))
        # 3: a sample is an average
        c = mid(2)
        x0, x1 = c[0] - 1.9, c[0] + 1.9
        xs = np.linspace(x0, x1, 4)
        g = VGroup(trace(FINE, x0, x1, c[1], 0.22, NV, 4, 0.9),
                   *[ok(Line([xs[i] + 0.05, c[1] + 0.22 * AVG2[i], 0], [xs[i + 1] - 0.05, c[1] + 0.22 * AVG2[i], 0],
                             color=BU, stroke_width=8)) for i in range(3)])
        out.append(VGroup(g, cap(2, Text("a sample averages", font_size=TS))))
        # 4: the Allan curve
        c = mid(3)
        kd = 0.95
        pts = [c + np.array([-1.8 + kd * np.log10(tt), kd * (np.log10(s / 1e-6) + 0.45), 0]) for tt, s in zip(TAU6, AD6)]
        g = VGroup(polyline(pts, WHITE, 5), *[ok(Dot(p, radius=0.05, color=WHITE)) for p in pts[::3]])
        out.append(VGroup(g, cap(3, MathTex(r"-\tfrac12:\ N \qquad +\tfrac12:\ K", font_size=MS))))
        # 5: gravity, a quarter turn
        c = mid(4)
        g = VGroup(drone_top(c, r=0.75), into_screen(c + np.array([1.4, 0.55, 0]), r=0.18))
        out.append(VGroup(g, cap(4, Text("gravity: not yaw", font_size=TS))))
        # 6: the star tracker field of view
        c = mid(5)
        h = 0.8
        g = VGroup(ok(Square(side_length=2 * h, color=WHITE, stroke_width=5).move_to(c)),
                   *[ok(Star(n=5, outer_radius=0.08, color=WHITE, fill_opacity=1, stroke_width=4)
                        .move_to(c + h * 0.9 * np.array([p[0], p[1], 0]))) for p in STARS],
                   ok(Arc(radius=0.55, start_angle=0, angle=1.5 * PI, arc_center=c, color=DIFF, stroke_width=6)))
        out.append(VGroup(g, cap(5, Text("roll is the weak axis", font_size=TS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the six ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("A gyro adds a wandering bias and white noise. Integrated, the noise spreads like the square root of time. "
               "And each sample is an average over delta t.")
        with self.S(txt, cite="M&C §4.7.1, pp. 143–144, Eqs. (4.31), (4.35); Wheeler et al. 2022, Eq. (7)",
                    tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][0], color=BU, scale_factor=1.05), run_time=0.9)
            for k in range(1, 3):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)
        txt = ("The Allan plot sorts the noises by slope. Gravity fixes roll and pitch, but not yaw. And a star tracker "
               "is worst about its boresight.")
        with self.S(txt, cite="Wheeler et al. 2022, §II, p. 4; M&C §5.1, p. 184; §4.2.3, p. 128", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            for k in range(3):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k + 3], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=BU),
                     Text("answer the two scaling questions first", font_size=TX, color=GREY_B),
                     Text("six functions  ·  gnclab check m06.L2", font_size=TX, color=GREY_B),
                     Text("derive D3 and D4 on paper", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        for k in (1, 2, 3):
            self.fitw(nxt[k], CX1 - CX0 - 0.3)
        txt = ("Next, open the lesson notebook. Answer the two scaling questions first. Then write the six functions, "
               "and run the lesson check. Derive D three and D four on paper.")
        with self.S(txt) as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
