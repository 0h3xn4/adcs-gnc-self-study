"""m10.L2 - Closed-loop software-in-the-loop (animated lecture).

Built on the approved M01 lectures and M04 L1 / M06 L2 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M06):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy from the same values the narration uses
  (asserted below): the thrust and attitude command of one example drone, its accelerometer
  reading, a two-loop cascade on a double integrator with a fast and a slow inner loop, the decay
  (1 - k)^n for two gains, a one-axis complementary filter in hover with two gains, and one example
  step response checked against R-STEP;
- after every animation a layout check reports content outside the grid, text below the phone
  minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m10.py, lesson m10 L2): the lecture never shows or says the
steady-state altitude error of a PD loop with a wrong mass (derivation D3, drill g_mass_error) or the
steady-state tilt error of the filter under a gyro bias (derivation D4, drill g_cf_bias): it names D3
and D4 instead, and the filter simulation shows the trade-off as unlabelled curves (no bias value, no
gain or step value next to an error value). It converts no gain k into a time constant (drill
g_cf_time_constant): the decay is shown against the step number n only. It shows no PD gain design
(drill g_pd_gains), no tilt or thrust formula for level acceleration (L1 drill g_tilt_for_accel; the
example asks for climb as well as north acceleration and is computed from F = m(a_cmd - g e3) only),
no mixer entries (D1), and not the heading construction the lesson asks the learner to find. It does
not answer the lesson's "Check yourself" questions or the notebook question on the pitch estimate
while accelerating, and it does not describe how the grader runs its scenarios.

Course conventions (lessons m10 L1, L2): N = NED (z down), B = FRD, gravity +g e3, thrust along -z_B,
q = q_BN scalar last, A(q) = A_BN passive (M&C), delta q = q (x) q_cmd^-1 (M&C Eq. 7.2),
f = a - g (specific force), predicted "down" in B = third column of A(q).
Every cited narration block is listed in L2_closed_loop_sil.sources.md.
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
NC = GREY_B          # frame N, neutral captions
TRU = GREEN          # the truth: plant, true state
EST = "#58c4dd"      # flight software, estimates
THR = YELLOW         # thrust, specific force, commands
GRV = RED            # gravity, failures

# sizes (phone minimum: MathTex 44, Text 30, stroke 4)
MT = 50
MS = 44
TX = 32
TS = 30
SW = 7

PAUSE = 1.5          # prediction pause (intended silence)
QPAUSE = 2.6         # quick-check pause (intended silence)
OVL = 0.3

D2R = np.pi / 180

# ----------------------------------------------------------------------------
# numbers (numpy only)
# ----------------------------------------------------------------------------
G0 = 9.81
E3 = np.array([0.0, 0.0, 1.0])

# chapter 3 example: m = 1.2 kg, a_cmd = 3 m/s^2 north and 1 m/s^2 up (NED: z = -1)
M_EX = 1.2
A_CMD = np.array([3.0, 0.0, -1.0])
F_EX = M_EX * (A_CMD - G0 * E3)                       # F = m (a_cmd - g e3)
T_EX = float(np.linalg.norm(F_EX))
ZB_EX = -F_EX / T_EX                                   # rotors push along -z_B: F = -T z_B
TILT_EX = float(np.degrees(np.arccos(ZB_EX @ E3)))
assert np.allclose(np.round(F_EX, 2), [3.60, 0.00, -12.97])
assert f"{T_EX:.2f}" == "13.46"
assert np.allclose(np.round(ZB_EX, 2), [-0.27, 0.00, 0.96])
assert f"{TILT_EX:.1f}" == "15.5"
assert ZB_EX[0] < 0      # body z leans back (south) at the top: the nose goes down (forward pitch)
MA_EX = M_EX * A_CMD      # the two parts of F, for the force triangle
MG_EX = -M_EX * G0 * E3
assert np.allclose(MA_EX + MG_EX, F_EX)

# chapter 4: ideal accelerometer readings (FRD), f = a - g = (non-gravity force) / m
F_TABLE = np.array([0.0, 0.0, -G0])                    # level on a table: a = 0
F_FALL = np.zeros(3)                                   # free fall: a = g
F_FLY = np.array([0.0, 0.0, -T_EX / M_EX])             # thrust only: -T/m along z_B, any tilt
assert np.allclose(F_TABLE, (np.zeros(3) - G0 * E3))
assert np.allclose(F_FALL, G0 * E3 - G0 * E3)
assert f"{F_FLY[2]:.2f}" == "-11.22"
# check with the attitude of the example: A_BN (a_N - g_N) for a pure pitch of the example tilt
_th = -TILT_EX * D2R                                   # nose down = negative pitch (3-2-1, nose up positive)
A_EX = np.array([[np.cos(_th), 0, -np.sin(_th)], [0, 1, 0], [np.sin(_th), 0, np.cos(_th)]])
assert np.allclose(A_EX[2], ZB_EX, atol=1e-12)         # row 3 of A_BN = body z in N
_a_true = F_EX / M_EX + G0 * E3                         # Newton: a = F/m + g e3 (N treated as inertial)
assert np.allclose(_a_true, A_CMD)
assert np.allclose(A_EX @ (_a_true - G0 * E3), F_FLY, atol=1e-12)
DOWN_MEAS = -F_FLY / np.linalg.norm(F_FLY)
assert np.allclose(DOWN_MEAS, E3)                      # "measured down" = body z: reads "level"


# chapter 2: two-loop cascade on a double integrator (computed on screen; generic numbers)
def cascade(tau, t_end=12.0, dt=0.001):
    """Outer PD on x'' = a, inner loop modelled as a first-order lag a' = (a_cmd - a)/tau."""
    kp, kd = 1.0, 1.4
    x = v = a = 0.0
    out = []
    for _ in range(int(round(t_end / dt))):
        cmd = kp * (1.0 - x) - kd * v
        a += dt * (cmd - a) / tau
        v += dt * a
        x += dt * v
        out.append(x)
    return np.arange(1, len(out) + 1) * dt, np.array(out)


T_CAS, Y_FAST = cascade(0.1)      # inner bandwidth 10 rad/s, outer about 1 rad/s
_, Y_SLOW = cascade(1.0)          # inner as slow as the outer
OS_FAST = Y_FAST.max() - 1
OS_SLOW = Y_SLOW.max() - 1
assert round(100 * OS_FAST) == 5 and round(100 * OS_SLOW) == 39

# chapter 5: decay (1 - k)^n of a tilt error, two gains
N_DEC = np.arange(0, 151)
K_BIG, K_SMALL = 0.05, 0.01
DEC_BIG = (1 - K_BIG) ** N_DEC
DEC_SMALL = (1 - K_SMALL) ** N_DEC
assert DEC_BIG[100] < 0.01 and DEC_SMALL[100] > 0.35


# chapter 5: one-axis complementary filter in hover (level and still), noisy accel, biased gyro
def cf_hover(k, n=2500, dt=0.004, bias=1.0 * D2R, sig_acc=2.0 * D2R, seed=3):
    rng = np.random.default_rng(seed)
    est = 0.0
    out = []
    for _ in range(n):
        est = est + bias * dt                          # gyro: true rate 0 + bias
        meas = rng.normal(0.0, sig_acc)                # accelerometer tilt: truth 0 + noise
        est = est + k * (meas - est)                   # a fraction k toward the measurement
        out.append(est)
    return np.array(out)


CF_SMALL = cf_hover(0.004)
CF_BIG = cf_hover(0.1)
_tail = slice(1500, None)
assert np.std(CF_BIG[_tail]) > 4 * np.std(CF_SMALL[_tail])            # large k: more noise
assert np.mean(CF_SMALL[_tail]) > 4 * abs(np.mean(CF_BIG[_tail]))     # small k: more bias offset
CF_SCALE = max(np.abs(CF_SMALL).max(), np.abs(CF_BIG).max())


# chapter 6: one example step response (second order, computed), checked against R-STEP
def step_resp(z=0.45, wn=1.1, t_end=6.0, n=601):
    t = np.linspace(0, t_end, n)
    wd = wn * np.sqrt(1 - z * z)
    y = 1 - np.exp(-z * wn * t) * (np.cos(wd * t) + z / np.sqrt(1 - z * z) * np.sin(wd * t))
    return t, y


T_ST, Y_ST = step_resp()
OS_ST = float(Y_ST.max() - 1)
T_PK = float(T_ST[Y_ST.argmax()])
LATE = float(np.abs(Y_ST[T_ST >= 3.0] - 1).max())
assert f"{OS_ST:.2f}" == "0.21" and OS_ST <= 0.25          # overshoot passes
assert T_PK > 3.0 and f"{T_PK:.1f}" == "3.2"                # the peak comes after three seconds
assert LATE > 0.15                                         # so the settling part fails
assert round(100 * OS_ST) == 21

# ----------------------------------------------------------------------------
# drawing helpers (as in M06 L2)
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


def drone_side(c, color=WHITE, s=1.0, ang=0.0):
    """Side view of a quadcopter (two rotors visible), rotated by ang (rad) about its centre."""
    def P(x, y):
        return c + s * np.array([x, y, 0])
    g = VGroup(ok(RoundedRectangle(width=1.5 * s, height=0.36 * s, corner_radius=0.08 * s, stroke_color=color,
                                   stroke_width=4, fill_color="#2a3b55", fill_opacity=1).move_to(c)),
               ok(Line(P(-0.75, 0.1), P(-1.35, 0.25), color=color, stroke_width=5)),
               ok(Line(P(0.75, 0.1), P(1.35, 0.25), color=color, stroke_width=5)),
               ok(Ellipse(width=1.0 * s, height=0.16 * s, color=color, stroke_width=4).move_to(P(-1.35, 0.36))),
               ok(Ellipse(width=1.0 * s, height=0.16 * s, color=color, stroke_width=4).move_to(P(1.35, 0.36))),
               ok(Triangle(color=EST, fill_color=EST, fill_opacity=1, stroke_width=4).scale(0.13 * s)
                  .rotate(-PI / 2).move_to(P(0.55, 0.0))))
    if ang:
        g.rotate(ang, about_point=c)
    return g


def noise_wave(a, b, color, amp=0.12, n=14, seed=0):
    rng = np.random.default_rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    nrm = np.array([-d[1], d[0], 0]) / max(np.linalg.norm(d), 1e-9)
    pts = [a + d * s + nrm * amp * (rng.uniform(-1, 1) if 0 < i < n else 0) for i, s in enumerate(np.linspace(0, 1, n + 1))]
    return polyline(pts, color, 5)


def plot_box(x0, x1, y0, y1, color=NC):
    """Two axes (left and bottom) of a small plot."""
    return VGroup(ok(Line([x0, y0, 0], [x1 + 0.1, y0, 0], color=color, stroke_width=4)),
                  ok(Line([x0, y0, 0], [x0, y1 + 0.1, 0], color=color, stroke_width=4)))


def curve(xs, ys, x0, x1, y0, y1, xr, yr, color, sw=5, opacity=1.0):
    X = x0 + (np.asarray(xs) - xr[0]) / (xr[1] - xr[0]) * (x1 - x0)
    Y = y0 + (np.asarray(ys) - yr[0]) / (yr[1] - yr[0]) * (y1 - y0)
    return polyline(np.stack([X, Y, np.zeros_like(X)], 1), color, sw, opacity)


class Lecture(LectureScene):
    lecture_id = "m10.L2"
    title = "Closed-loop software-in-the-loop"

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
        self.ch_worlds()
        self.ch_cascade()
        self.ch_command()
        self.ch_accel()
        self.ch_filter()
        self.ch_reqs()
        self.ch_recap()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def worlds(self, c, s=1.0, labels=True):
        """Plant (truth) | wall | flight software, with the sensor and rotor arrows."""
        w, h = 4.4 * s, 3.1 * s
        lc = c + np.array([-3.15 * s, 0, 0])
        rc = c + np.array([3.15 * s, 0, 0])
        lbox = ok(RoundedRectangle(width=w, height=h, corner_radius=0.15, stroke_color=TRU, stroke_width=5,
                                   fill_color="#132e25", fill_opacity=1).move_to(lc))
        rbox = ok(RoundedRectangle(width=w, height=h, corner_radius=0.15, stroke_color=EST, stroke_width=5,
                                   fill_color="#13253d", fill_opacity=1).move_to(rc))
        wall = ok(Rectangle(width=0.32 * s, height=h + 0.3 * s, stroke_color=NC, stroke_width=4, fill_color=GREY_D,
                            fill_opacity=1).move_to(c))
        g = VGroup(lbox, rbox, wall)
        if labels:
            lt = Text("plant: the truth", font_size=TX, color=TRU).move_to(lc + np.array([0, h / 2 - 0.4, 0]))
            rt = Text("flight software", font_size=TX, color=EST).move_to(rc + np.array([0, h / 2 - 0.4, 0]))
            g.add(lt, rt)
        return g, lc, rc

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 10 · about 9 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(card, CX1 - CX0 - 0.6)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.mark_small(card[0])

        # LADEE: three test stages
        moon = ok(Circle(radius=1.0, color=GREY_B, stroke_width=5, fill_color="#3a4658", fill_opacity=1)
                  .move_to([-4.6, 1.2, 0]))
        orbit = ok(Ellipse(width=3.0, height=1.0, color=NC, stroke_width=4).move_to(moon).rotate(-0.25))
        sat = ok(Square(side_length=0.3, color=WHITE, fill_color=WHITE, fill_opacity=1, stroke_width=4)
                 .move_to(orbit.point_from_proportion(0.1)))
        name = VGroup(Text("LADEE (NASA)", font_size=36, color=WHITE, weight="BOLD"),
                      Text("lunar dust environment", font_size=TS, color=NC)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        name.move_to([1.6, 1.5, 0])
        stages = VGroup(chip("workstation", EST, w=3.7, h=0.95), chip("flight-like CPU", WHITE, w=3.7, h=0.95),
                        chip("avionics units", THR, w=3.7, h=0.95)).arrange(RIGHT, buff=0.55)
        stages.move_to([0, -1.5, 0])
        arrs = VGroup(*[ok(arrow2(stages[i].get_right() + 0.05 * RIGHT, stages[i + 1].get_left() + 0.05 * LEFT,
                                  NC, 5, 0.18)) for i in range(2)])
        cap = Text("tested in stages, in the loop", font_size=TS, color=NC).move_to([0, -2.6, 0])
        txt = ("Welcome to Module ten, lesson two. NASA built the Ladee spacecraft to study the dust environment "
               "of the Moon. Its flight software was tested in stages. First as models on a workstation. Then on "
               "flight-like processors. And finally on development units of the flight avionics.")
        with self.S(txt, cite="Gundy-Burlet 2013, abstract, p. 1; §V, pp. 4–5") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, max(0.0, T[1][0] - 0.2))
            self.play(FadeOut(card), FadeIn(moon), FadeIn(orbit), FadeIn(sat), FadeIn(name), run_time=1.2)
            self.play(MoveAlongPath(sat, orbit), run_time=2.0, rate_func=linear)
            self.at(t, T[2][0])
            self.play(FadeIn(cap), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(stages[0]), run_time=0.8)
            self.at(t, T[4][0])
            self.play(GrowArrow(arrs[0]), FadeIn(stages[1]), run_time=0.9)
            self.at(t, T[5][0])
            self.play(GrowArrow(arrs[1]), FadeIn(stages[2]), run_time=0.9)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("You are in Module ten, lesson two. Lesson one gave you the plant, a six DOF model of your drone. "
               "Today you close every loop around it. In lesson three, the inner loop moves to C.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[1], color=YELLOW, scale_factor=1.08), run_time=1.4)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[0], color=GREY_B, scale_factor=1.06), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[2], color=GREY_B, scale_factor=1.06), run_time=1.2)

        # recap of M10 L1 -------------------------------------------------------
        h_back = band_title("From lesson 1")
        th = self.l1_thumbs()
        txt = ("First, a short look back. N points north, east and down, and B points front, right and down. "
               "The rotors push along minus z of the body. And the mixer turns four rotor thrusts into the thrust "
               "and three torques.")
        with self.S(txt, cite="course model, lesson m10 L1; M&C §3.3.1, p. 79") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back), FadeIn(th[0], scale=0.9)], rt=1.0)
            for k in range(1, 3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Text("1 · build the cascade of loops,", font_size=TX),
            Text("     with a mixer and an attitude filter", font_size=TX),
            Text("2 · explain what a quadrotor's", font_size=TX),
            Text("     accelerometer measures", font_size=TX),
            Text("3 · check a noisy SIL run", font_size=TX),
            Text("     against requirements", font_size=TX),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.26)
        for k in (1, 3, 5):
            goals[k].shift(0.55 * RIGHT)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. Build the cascade of loops, with a mixer and an attitude "
               "filter. Explain what the accelerometer of a quadrotor measures. And check a noisy simulation "
               "against its requirements.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k, grp in enumerate((goals[0:2], goals[2:4], goals[4:6])):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(grp, shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["Two worlds", "Loops inside loops", "From acceleration to attitude",
                        "What the accelerometer feels", "The complementary filter", "Pass or fail", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Six ideas, then a recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l1_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.2)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.45, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.5, 0])

        def two(a, b):
            return VGroup(Text(a, font_size=TS), Text(b, font_size=TS)).arrange(DOWN, buff=0.12)
        # 1: NED in side view (north right, down down), gravity
        c = mid(0) + np.array([-0.9, 0.9, 0])
        g = VGroup(ok(arrow2(c, c + 1.9 * RIGHT, NC, 6, 0.22)), ok(arrow2(c, c + 1.9 * DOWN, NC, 6, 0.22)),
                   ok(arrow2(c + np.array([1.4, -0.6, 0]), c + np.array([1.4, -2.0, 0]), GRV, 7, 0.24)))
        g.add(MathTex(r"n_1", font_size=MS, color=NC).next_to(g[0].get_end(), UP, buff=0.12),
              MathTex(r"n_3", font_size=MS, color=NC).next_to(g[1].get_end(), LEFT, buff=0.15),
              MathTex(r"g\,\mathbf e_3", font_size=MS, color=GRV).next_to(g[2], RIGHT, buff=0.12))
        out.append(VGroup(g, cap(0, two("NED and FRD", "z points down"))))
        # 2: thrust along -z_B
        c = mid(1) + np.array([0, -0.6, 0])
        d = drone_side(c, s=0.85, ang=-12 * D2R)
        up = np.array([np.sin(12 * D2R), np.cos(12 * D2R), 0])
        tarr = ok(arrow2(c + 0.25 * up, c + 1.9 * up, THR, 7, 0.24))
        lab = MathTex(r"-\mathbf z_B", font_size=MS, color=THR).next_to(tarr.get_end(), RIGHT, buff=0.15)
        out.append(VGroup(VGroup(d, tarr, lab), cap(1, two("thrust along", "minus body z"))))
        # 3: mixer
        c = mid(2)
        mx = VGroup(MathTex(r"\begin{bmatrix}T\\L\\M\\N\end{bmatrix}", font_size=MS),
                    MathTex(r"=\,B", font_size=MS, color=THR),
                    MathTex(r"\mathbf f", font_size=MS, color=EST)).arrange(RIGHT, buff=0.18).move_to(c)
        out.append(VGroup(mx, cap(2, two("mixer: 4 thrusts", "to T and 3 torques"))))
        return out

    # ==================================================================
    # 1 · Two worlds
    # ==================================================================
    def ch_worlds(self):
        hd = self.heading("1 · Two worlds")
        ws = drone_side(np.array([-4.2, 0.4, 0]), s=0.8)
        pc = Text("your PC", font_size=TX, color=EST).move_to([3.0, 1.6, 0])
        mon = ok(RoundedRectangle(width=2.8, height=1.7, corner_radius=0.1, stroke_color=EST, stroke_width=5)
                 .move_to([3.0, 0.2, 0]))
        stand = ok(Line([3.0, -0.65, 0], [3.0, -1.1, 0], color=EST, stroke_width=6))
        base = ok(Line([2.4, -1.1, 0], [3.6, -1.1, 0], color=EST, stroke_width=6))
        code = VGroup(*[ok(Line([1.95, 0.7 - 0.3 * i, 0], [1.95 + w, 0.7 - 0.3 * i, 0], color=EST, stroke_width=6))
                        for i, w in enumerate((1.6, 1.1, 1.8, 0.9))])
        loop = VGroup(ok(CurvedArrow(np.array([-2.6, 1.0, 0]), np.array([1.3, 1.0, 0]), angle=-0.6, color=THR,
                                     stroke_width=5)),
                      ok(CurvedArrow(np.array([1.3, -0.4, 0]), np.array([-2.6, -0.4, 0]), angle=-0.6, color=THR,
                                     stroke_width=5)))
        notes = VGroup(Text("not the target processor", font_size=TS, color=NC),
                       Text("target test bed: expensive, few real-time debug tools", font_size=TS, color=NC)
                       ).arrange(DOWN, buff=0.22).move_to([0, -2.3, 0])
        self.fitw(notes, CX1 - CX0 - 0.4)
        txt = ("In software in the loop, your flight software runs on a workstation, not on its target processor. "
               "It runs in a closed loop with a simulated vehicle. Testing on the target needs an expensive test bed, "
               "and has few tools for debugging in real time.")
        with self.S(txt, cite="NASA Tech Briefs NPO-30689 (JPL, 2004)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(pc), FadeIn(mon), FadeIn(stand), FadeIn(base), FadeIn(code)], rt=1.0)
            self.play(FadeIn(notes[0]), run_time=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(ws), Create(loop[0]), run_time=1.2)
            self.play(Create(loop[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(notes[1]), run_time=0.9)

        W, lc, rc = self.worlds(np.array([0, 0.35, 0]))
        lbox, rbox, wall, lt, rt = W
        dr = drone_side(lc + np.array([0, -0.15, 0]), s=0.7, ang=-10 * D2R)
        tm = MathTex(r"m_{\rm true},\ \mathbf x_{\rm true}", font_size=MS, color=TRU).move_to(lc + np.array([0, -0.95, 0]))
        y_s = 0.35 - 1.95
        sens = ok(arrow2([lc[0] + 1.0, y_s, 0], [rc[0] - 1.0, y_s, 0], THR, 6, 0.22))
        wave = noise_wave([lc[0] + 1.0, y_s - 0.32, 0], [rc[0] - 1.2, y_s - 0.32, 0], THR, 0.1, 18, 4)
        slab = Text("sensors only", font_size=TS, color=THR).move_to([0, y_s - 0.85, 0])
        sq = VGroup(Text("noisy", font_size=TS, color=EST), Text("biased", font_size=TS, color=EST),
                    Text("sampled", font_size=TS, color=EST)).arrange(DOWN, buff=0.12).move_to(rc + np.array([0, -0.6, 0]))
        txt = ("Picture two worlds, with a wall between them. On one side, the truth. The plant, with its true mass "
               "and its true state. On the other side, the flight software. It sees only sensor outputs. They are "
               "noisy, biased and sampled.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(lbox), FadeIn(rbox), FadeIn(wall)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(lt), FadeIn(dr), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(tm), run_time=0.9)
            self.at(t, T[3][0])
            self.play(FadeIn(rt), run_time=0.9)
            self.at(t, T[4][0])
            self.play(GrowArrow(sens), FadeIn(slab), run_time=1.2)
            self.at(t, T[5][0])
            self.play(Create(wave), FadeIn(sq), run_time=1.2)

        nom = MathTex(r"m_{\rm nom}", font_size=MS, color=EST).move_to(rc + np.array([0, 0.5, 0]))
        txt = ("The flight software also uses the nominal vehicle parameters. The plant may use different, true values. "
               "Keep the two worlds apart in your code.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(nom), run_time=1.0)
            self.at(t, T[1][0])
            self.play(Indicate(tm, color=TRU, scale_factor=1.15), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Indicate(wall, color=WHITE, scale_factor=1.05), run_time=1.2)

        q = Text("may read the true state?", font_size=TX, color=WHITE).move_to([0, 2.45, 0])
        txt = "Time for a quick check. Which side of the wall may read the true state?"
        with self.S(txt, tone="question") as t:
            self.play(FadeIn(q), run_time=0.8)
        self.wait(QPAUSE)

        peek = ok(arrow2(rc + np.array([-0.9, 0.3, 0]), tm.get_right() + np.array([0.2, 0.05, 0]), GRV, 6, 0.22))
        cross = VGroup(ok(Line([-0.35, 0.35, 0], [0.35, -0.35, 0], color=GRV, stroke_width=9)),
                       ok(Line([-0.35, -0.35, 0], [0.35, 0.35, 0], color=GRV, stroke_width=9)))
        _a, _b = peek.get_start(), peek.get_end()
        cross.move_to(_a + (_b - _a) * (_a[0] - wall.get_center()[0]) / (_a[0] - _b[0]))
        nothing = Text("the SIL proves nothing", font_size=TS, color=GRV).move_to([0, -2.85, 0])
        txt = ("Only the plant, and the sensor models that sample it. If the controller reads the true mass, your "
               "SIL proves nothing.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(lbox, color=TRU, scale_factor=1.04), Indicate(sens, color=THR), run_time=1.3)
            self.at(t, T[1][0])
            self.play(FadeOut(slab), GrowArrow(peek), run_time=1.0)
            self.play(Create(cross), FadeIn(nothing), run_time=0.9)
        key = Text("flight software sees sensors, never the truth", font_size=TX, color=EST).move_to([0, 2.45, 0])
        self.fitw(key, CX1 - CX0 - 0.4)
        with self.S("The flight software sees sensors, never the truth.", tone="key") as t:
            self.play(FadeOut(q), FadeIn(key), run_time=0.8)

    # ==================================================================
    # 2 · Loops inside loops
    # ==================================================================
    def chain(self, x, y_top, w=3.9, h=0.58, gap=0.37, labels=True):
        names = ["position PID", "thrust, attitude", "attitude P", "rate PID", "allocation", "plant"]
        cols = [WHITE, THR, WHITE, WHITE, THR, TRU]
        sig = [r"\mathbf a_{cmd}", r"T,\ q_{cmd}", r"\boldsymbol\omega_{cmd}", r"\boldsymbol\tau", r"\mathbf f"]
        chips = VGroup()
        for i, (n, c) in enumerate(zip(names, cols)):
            ch = chip(n, c, w=w, h=h, fs=TS)
            ch.move_to([x, y_top - i * (h + gap), 0])
            chips.add(ch)
        arrs = VGroup(*[ok(arrow2(chips[i].get_bottom(), chips[i + 1].get_top(), NC, 5, 0.16)) for i in range(5)])
        labs = VGroup()
        if labels:
            for i in range(5):
                labs.add(MathTex(sig[i], font_size=MS, color=EST).next_to([chips[i].get_right()[0], arrs[i].get_center()[1], 0], RIGHT, buff=0.2))
        return chips, arrs, labs

    def ch_cascade(self):
        hd = self.heading("2 · Loops inside loops")
        # a quadrotor moves sideways only by tilting
        c = np.array([-3.3, -0.2, 0])
        d0 = drone_side(c, s=1.0)
        d1 = drone_side(c, s=1.0, ang=-15 * D2R)
        up1 = np.array([np.sin(15 * D2R), np.cos(15 * D2R), 0])
        thr = ok(arrow2(c + 0.3 * up1, c + 2.3 * up1, THR, 7, 0.24))
        side = ok(arrow2(c + np.array([1.8, -1.6, 0]), c + np.array([3.4, -1.6, 0]), WHITE, 6, 0.22))
        facts = VGroup(Text("4 inputs", font_size=TX, color=THR), Text("6 degrees of freedom", font_size=TX)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([3.4, 1.4, 0])
        tilt = Text("sideways only by tilting", font_size=TX, color=WHITE).move_to([3.4, -0.4, 0])
        txt = ("Your quadrotor has four inputs, but six degrees of freedom. It moves sideways only by tilting. So the "
               "controller is a chain of loops, and each loop commands the one inside it.")
        with self.S(txt, cite="FBS §15.4, p. 15-18 (cascade control)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(d0), FadeIn(facts)], rt=1.0)
            self.at(t, T[1][0])
            self.play(Transform(d0, d1), GrowFromPoint(thr, c), run_time=1.6)
            self.play(GrowArrow(side), FadeIn(tilt), run_time=1.0)

        chips, arrs, labs = self.chain(-4.15, 2.35)
        txt = ("Position gives an acceleration command. That sets the thrust and an attitude command. Attitude gives "
               "a rate command. Rate gives three torques. And the allocation turns them into four rotor thrusts.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(chips[0])], keep=[hd], rt=0.9)
            for k in range(5):
                self.at(t, max(0.0, T[k][0] + 0.4))
                self.play(GrowArrow(arrs[k]), FadeIn(labs[k]), FadeIn(chips[k + 1]), run_time=0.9)

        speed = ok(arrow2([0.9, 2.3, 0], [0.9, -2.4, 0], THR, 8, 0.3))
        slow = Text("slow", font_size=TX, color=NC).next_to([0.9, 2.1, 0], RIGHT, buff=0.35)
        fast = Text("fast", font_size=TX, color=THR).next_to([0.9, -2.2, 0], RIGHT, buff=0.35)
        ten = VGroup(Text("inner loop:", font_size=TX, color=THR),
                     Text("10× the bandwidth", font_size=TX, color=THR)).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        ten.next_to([0.9, 0.0, 0], RIGHT, buff=0.35)
        txt = ("The inner loops must be faster. Then the outer loop can treat the inner loop as nearly ideal. In a "
               "vectored thrust example of the Feedback Systems book, the inner loop gets ten times the bandwidth of "
               "the outer one.")
        with self.S(txt, cite="FBS Example 12.9, pp. 12-27–12-28") as t:
            T = self.sent_times(t, txt)
            self.play(GrowArrow(speed), FadeIn(slow), FadeIn(fast), run_time=1.4)
            self.at(t, T[2][0])
            self.play(FadeIn(ten), run_time=1.0)

        # prediction: inner as slow as the outer
        x0, x1, y0, y1 = -5.6, 5.9, -2.3, 1.8
        ax = plot_box(x0, x1, y0, y1)
        xr, yr = (0, 12), (0, 1.5)
        ref = dashed([x0, y0 + (1 - yr[0]) / (yr[1] - yr[0]) * (y1 - y0), 0],
                     [x1, y0 + (1 - yr[0]) / (yr[1] - yr[0]) * (y1 - y0), 0], NC, 4)
        xl = Text("time", font_size=TS, color=NC).move_to([x1 - 0.5, y0 - 0.4, 0])
        rl = Text("target", font_size=TS, color=NC).move_to([x0 + 0.8, y0 + (1 / 1.5) * (y1 - y0) + 0.35, 0])
        cf = curve(T_CAS[::20], Y_FAST[::20], x0, x1, y0, y1, xr, yr, THR, 6)
        cs = curve(T_CAS[::20], Y_SLOW[::20], x0, x1, y0, y1, xr, yr, GRV, 6)
        lf = Text(f"inner 10× faster: {round(100 * OS_FAST)} %", font_size=TS, color=THR)
        ls = Text(f"inner as slow: {round(100 * OS_SLOW)} %", font_size=TS, color=GRV)
        leg = VGroup(Text("overshoot", font_size=TS, color=NC), lf, ls).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        leg.move_to([3.2, -1.2, 0])
        txt = "Before I show it. What happens if the inner loop is as slow as the outer one?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(ax), FadeIn(ref), FadeIn(xl), FadeIn(rl)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        txt = ("Let's simulate a simple case. With a ten times faster inner loop, the step is clean. With equal "
               "speeds, the overshoot grows from five to thirty nine percent.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(Create(cf), FadeIn(leg[0]), FadeIn(lf), run_time=2.0)
            self.at(t, T[2][0])
            self.play(Create(cs), FadeIn(ls), run_time=2.0)

        chips2, arrs2, labs2 = self.chain(-4.15, 2.35, labels=False)
        order = ok(arrow2([-1.5, -2.6, 0], [-1.5, 2.4, 0], THR, 8, 0.3))
        tune = Text("tune from the inside out", font_size=TX, color=THR).next_to([-1.1, 0.7, 0], RIGHT, buff=0)
        integ = VGroup(Text("position: add an integrator", font_size=TS, color=WHITE),
                       Text("removes a steady error,", font_size=TS, color=NC),
                       Text("for example a wrong mass", font_size=TS, color=NC),
                       Text("without it: derivation D3", font_size=TS, color=EST)).arrange(DOWN, aligned_edge=LEFT,
                                                                                           buff=0.16)
        integ.next_to([-1.1, -1.15, 0], RIGHT, buff=0)
        txt = ("Design and tune loop by loop, from the inside out. And give the position loop an integrator. "
               "Integral action removes a steady error, for example from a wrong mass. Derivation D three shows what "
               "happens without it.")
        with self.S(txt, cite="FBS §15.4, p. 15-19; §11.1, p. 11-4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(chips2), FadeIn(arrs2)], keep=[hd], rt=1.0)
            self.play(GrowArrow(order), FadeIn(tune), run_time=1.3)
            self.at(t, T[1][0])
            self.play(Indicate(chips2[0], color=THR, scale_factor=1.06), FadeIn(integ[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(integ[1:3]), run_time=0.9)
            self.at(t, T[3][0])
            self.play(FadeIn(integ[3]), run_time=0.8)

        key = VGroup(Text("inner loops fast,", font_size=TX, color=THR), Text("outer loops slow", font_size=TX, color=THR)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).next_to([-1.1, 2.05, 0], RIGHT, buff=0)
        with self.S("Inner loops fast, outer loops slow. Tune from the inside out.",
                    cite="FBS §15.4, p. 15-19; Example 12.9, p. 12-28", tone="key") as t:
            self.play(FadeIn(key), run_time=0.8)

    # ==================================================================
    # 3 · From acceleration to attitude
    # ==================================================================
    def ch_command(self):
        hd = self.heading("3 · From acceleration to attitude")
        eq = MathTex(r"\mathbf F", r"=", r"m\,(\mathbf a_{cmd} - g\,\mathbf e_3)", font_size=60)
        eq[0].set_color(THR)
        eq.move_to([0, 1.9, 0])
        rot = Text("rotors push only along minus body z", font_size=TX, color=NC).move_to([0, 0.6, 0])
        self.fitw(rot, CX1 - CX0 - 0.5)
        newton = MathTex(r"m\,\mathbf a = \mathbf F + m g\,\mathbf e_3", font_size=MS, color=NC).move_to([0, -0.8, 0])
        ned = Text("NED: gravity is plus g along down", font_size=TS, color=GRV).move_to([0, -1.9, 0])
        txt = ("The position loop asks for an acceleration. But the rotors can only push along minus z of the body. "
               "Newton's law in N gives the force they must make. F is m times a command, minus m g e three.")
        with self.S(txt, cite="M&C §3.3.1, p. 79; course frames (m10 L1)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd)], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(rot), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(newton), FadeIn(ned), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Write(eq), run_time=1.6)

        # worked example: side view, north to the right, up on screen (NED z down)
        k = 0.2
        o = np.array([-4.4, -2.6, 0])

        def scr(v):            # NED (north, east, down) -> screen (north right, up)
            return np.array([v[0], -v[2], 0.0])
        ma = ok(arrow2(o, o + k * scr(MA_EX), WHITE, 6, 0.2))
        mg = ok(arrow2(o + k * scr(MA_EX), o + k * scr(MA_EX + MG_EX), GRV, 6, 0.22))
        Fa = ok(arrow2(o, o + k * scr(F_EX), THR, 8, 0.26))
        lma = MathTex(r"m\mathbf a_{cmd}", font_size=MS, color=WHITE).next_to(ma, DOWN, buff=0.15).shift(0.4 * RIGHT)
        lmg = MathTex(r"-m g\,\mathbf e_3", font_size=MS, color=GRV).next_to(mg, RIGHT, buff=0.15)
        lF = MathTex(r"\mathbf F", font_size=MT, color=THR).next_to(Fa.get_center(), LEFT, buff=0.35)
        given = VGroup(MathTex(r"m = 1.2\ \mathrm{kg}", font_size=MS),
                       VGroup(MathTex(r"\mathbf a_{cmd} =", font_size=MS), col_vector(A_CMD, 1, font_size=MS)
                              ).arrange(RIGHT, buff=0.2)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        given.move_to([2.2, 1.0, 0])
        dirs = Text("3 north, 1 up (z = −1)", font_size=TS, color=NC).next_to(given, DOWN, buff=0.25)
        Fv = VGroup(MathTex(r"\mathbf F =", font_size=MS, color=THR), col_vector(F_EX, 2, font_size=MS),
                    MathTex(r"\mathrm N", font_size=MS)).arrange(RIGHT, buff=0.2).move_to([2.2, -1.9, 0])
        txt = ("Let's compute one. The drone has a mass of one point two kilograms. It should accelerate three meters "
               "per second squared north, and one up. Then F is three point six, zero, and minus twelve point nine "
               "seven newtons.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(given[0])], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(given[1]), FadeIn(dirs), run_time=1.0)
            self.play(GrowArrow(ma), FadeIn(lma), run_time=1.0)
            self.at(t, T[3][0])
            self.play(GrowArrow(mg), FadeIn(lmg), run_time=1.0)
            self.play(GrowArrow(Fa), FadeIn(lF), FadeIn(Fv), run_time=1.2)

        c = np.array([-2.3, -0.3, 0])
        dr = drone_side(c, s=0.85, ang=-TILT_EX * D2R)
        upv = scr(-ZB_EX)
        ta = ok(arrow2(c + 0.25 * upv, c + 2.2 * upv, THR, 7, 0.24))
        vert = dashed(c, c + 2.4 * UP, NC, 4)
        arc = ok(Arc(radius=1.5, start_angle=PI / 2, angle=-TILT_EX * D2R, arc_center=c, color=WHITE, stroke_width=5))
        tl = MathTex(rf"{TILT_EX:.1f}^\circ", font_size=MS).move_to(c + 1.7 * dirv(90 - TILT_EX - 22) + 0.45 * RIGHT)
        res = VGroup(MathTex(rf"T = |\mathbf F| = {T_EX:.2f}\ \mathrm N", font_size=MS, color=THR),
                     VGroup(MathTex(r"\mathbf z_B = -\mathbf F/T =", font_size=MS, color=EST),
                            col_vector(ZB_EX, 2, font_size=MS)).arrange(RIGHT, buff=0.2)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to([3.0, 0.1, 0])
        txt = ("One vector now fixes two things. The thrust is its length, thirteen point four six newtons. And the "
               "body's z axis points exactly opposite to it. Here, that is a tilt of fifteen point five degrees.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(dr), FadeIn(vert)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(ta), FadeIn(res[0]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(res[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Create(arc), FadeIn(tl), run_time=1.2)

        # heading free; rows of A_BN; the trap
        steps = VGroup(Tex(r"heading: still free, set it with $\psi$", font_size=MS, color=WHITE),
                       Tex(r"stack the body axes as the rows of $A_{BN}$", font_size=MS, color=WHITE),
                       Tex(r"convert $A_{BN}$ to $q_{cmd}$", font_size=MS, color=WHITE),
                       Tex(r"trap: $\mathbf y_B = \mathbf z_B \times \mathbf x_c$ is slightly off $\psi$",
                           font_size=MS, color=GRV),
                       Tex(r"when tilted: find the exact construction", font_size=MS, color=EST)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(steps, CX1 - CX0 - 0.6)
        steps.move_to([0, -0.15, 0])
        txt = ("The heading is still free. You set it with the yaw angle, as in three two one Euler angles. "
               "Stack the three body axes as the rows of A B N, and convert to a quaternion. One trap. A simple "
               "cross product construction gives a heading slightly off the yaw angle when the drone tilts. Finding the exact "
               "one is your job.")
        with self.S(txt, cite="M&C §2.9.6, p. 55; §2.4, p. 27") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(steps[0])], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(steps[1]), FadeIn(steps[2]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(steps[3]), run_time=1.0)
            self.at(t, T[5][0])
            self.play(FadeIn(steps[4]), run_time=0.9)

        att = VGroup(MathTex(r"\delta q = q \otimes q_{cmd}^{-1}", font_size=MT, color=EST),
                     Text("proportional law → rate command", font_size=TS, color=WHITE),
                     Text("sign: take the short way round", font_size=TS, color=THR)).arrange(DOWN, buff=0.4)
        att.move_to([0, 0.2, 0])
        txt = ("The attitude loop compares the estimate with this command. It uses the error quaternion, q times the "
               "inverse of q command, and returns a rate command. Choose its sign so that the drone takes the short "
               "way round.")
        with self.S(txt, cite="M&C §7.2, p. 289, Eq. (7.2); p. 291, Eq. (7.12)") as t:
            T = self.sent_times(t, txt)
            self.swap([Write(att[0])], keep=[hd], rt=1.2)
            self.at(t, T[1][0] + 1.6)
            self.play(FadeIn(att[1]), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(att[2]), run_time=0.9)

        # quick check: which way does the nose go?
        c = np.array([-2.6, -0.4, 0])
        dl = drone_side(c, s=1.0)
        north = ok(arrow2([-3.9, -2.3, 0], [-1.5, -2.3, 0], WHITE, 6, 0.22))
        nl = Text("north", font_size=TS).next_to(north, RIGHT, buff=0.2)
        front = Text("front", font_size=TS, color=EST).move_to(c + np.array([0.6, -0.6, 0]))
        q = Text("nose up or nose down?", font_size=TX, color=WHITE).move_to([3.3, 1.4, 0])
        txt = "Time for a quick check. The drone faces north and must speed up northward. Does the nose go up or down?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(dl), FadeIn(north), FadeIn(nl), FadeIn(front), FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(QPAUSE)

        dn = drone_side(c, s=1.0, ang=-TILT_EX * D2R)
        up2 = scr(-ZB_EX)
        ta2 = ok(arrow2(c + 0.3 * up2, c + 2.4 * up2, THR, 7, 0.24))
        ans = Text("nose down", font_size=TX, color=THR).move_to([3.3, 0.5, 0])
        txt = ("Down. The thrust must lean forward, so the body's z axis leans back. The nose drops.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(Transform(dl, dn), FadeOut(front), run_time=1.6)
            self.at(t, T[1][0])
            self.play(GrowFromPoint(ta2, c), FadeIn(ans), run_time=1.2)
        key = VGroup(Text("one force vector:", font_size=TX, color=THR), Text("thrust and tilt", font_size=TX, color=THR)
                     ).arrange(DOWN, buff=0.12).move_to([3.3, -0.6, 0])
        with self.S("One force vector sets the thrust and the tilt. Only the heading is yours to choose.",
                    cite="M&C §3.3.1, p. 79", tone="key") as t:
            self.play(FadeIn(key), run_time=0.8)

    # ==================================================================
    # 4 · What the accelerometer feels
    # ==================================================================
    def ch_accel(self):
        hd = self.heading("4 · What the accelerometer feels")
        eq = MathTex(r"\mathbf f", r"=", r"\mathbf a - \mathbf g", font_size=64)
        eq[0].set_color(THR)
        eq.move_to([0, 1.8, 0])
        sf = VGroup(Text("specific force:", font_size=TX, color=THR),
                    Text("all external forces except gravity, per unit mass", font_size=TX)
                    ).arrange(DOWN, buff=0.2).move_to([0, 0.2, 0])
        self.fitw(sf, CX1 - CX0 - 0.4)
        txt = ("An accelerometer measures specific force. That is the sum of all external forces except gravity, per "
               "unit mass. In vector form, f equals a minus g.")
        with self.S(txt, cite="Martin & Sarras 2016, §II, p. 2; M&C §3.3.1, p. 79") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd)], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(sf), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Write(eq), run_time=1.5)

        # three cases: table, free fall, flying (side views; f in body components, FRD)
        xs = [-4.4, 0.0, 4.4]
        yd = 0.45
        k = 0.13
        cap = [Text("on a table", font_size=TS, color=NC), Text("free fall", font_size=TS, color=NC),
               Text("flying, tilted", font_size=TS, color=NC)]
        for x, cp in zip(xs, cap):
            cp.move_to([x, -2.8, 0])
        table = ok(Line([xs[0] - 1.6, yd - 0.17, 0], [xs[0] + 1.6, yd - 0.17, 0], color=NC, stroke_width=6))
        d_t = drone_side(np.array([xs[0], yd, 0]), s=0.8)
        d_f = drone_side(np.array([xs[1], yd, 0]), s=0.8)
        d_y = drone_side(np.array([xs[2], yd, 0]), s=0.8, ang=-TILT_EX * D2R)
        f_t = ok(arrow2([xs[0], yd + 0.3, 0], [xs[0], yd + 0.3 + k * G0, 0], THR, 7, 0.24))
        fall = ok(arrow2([xs[1] + 1.75, yd + 0.4, 0], [xs[1] + 1.75, yd - 0.8, 0], NC, 6, 0.22))
        fall_l = MathTex(r"\mathbf a = \mathbf g", font_size=MS, color=NC).next_to(fall, RIGHT, buff=0.15)
        upv = np.array([np.sin(TILT_EX * D2R), np.cos(TILT_EX * D2R), 0])
        cy = np.array([xs[2], yd, 0])
        f_y = ok(arrow2(cy + 0.3 * upv, cy + (0.3 + k * abs(F_FLY[2])) * upv, THR, 7, 0.24))
        v_t = col_vector(F_TABLE, 2, font_size=MS).move_to([xs[0], -1.45, 0])
        v_f = col_vector(F_FALL, 2, font_size=MS).move_to([xs[1], -1.45, 0])
        v_y = col_vector(F_FLY, 2, font_size=MS).move_to([xs[2], -1.45, 0])
        lab_f = MathTex(r"\mathbf f_B", font_size=MS, color=THR).next_to(f_t, RIGHT, buff=0.2)
        txt = "On a table, a is zero. So the sensor reads minus g along its down axis. In free fall, it reads zero."
        with self.S(txt, cite="Martin & Sarras 2016, §II, p. 2; M&C §3.3.1, p. 79") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(table), FadeIn(d_t), FadeIn(cap[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(f_t), FadeIn(lab_f), FadeIn(v_t), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(d_f), FadeIn(cap[1]), GrowArrow(fall), FadeIn(fall_l), run_time=1.0)
            self.play(FadeIn(v_f), run_time=0.8)
        cols = [table, d_t, f_t, lab_f, v_t, cap[0], d_f, fall, fall_l, v_f, cap[1]]

        hint = VGroup(Text("a common assumption:", font_size=TX, color=NC),
                      Text("the reading is gravity in body axes", font_size=TX, color=WHITE),
                      Text("so it points up and shows the tilt", font_size=TX, color=WHITE),
                      Text("in flight: a rather poor approximation", font_size=TX, color=GRV)
                      ).arrange(DOWN, buff=0.3)
        self.fitw(hint, CX1 - CX0 - 0.6)
        hint.move_to([0, 0.1, 0])
        txt = ("Many control laws that use only inertial sensors assume something simple. The reading is gravity in "
               "body axes, so it points up and shows the tilt. In flight, researchers call that a rather poor "
               "approximation.")
        with self.S(txt, cite="Martin & Sarras 2016, §I, p. 1") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hint[0])], keep=[hd], rt=0.9)
            self.at(t, T[1][0])
            self.play(FadeIn(hint[1:3]), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(hint[3]), run_time=0.9)

        q = Text("tilted and speeding up: where does f point?", font_size=TX, color=WHITE).move_to([0, 2.55, 0])
        self.fitw(q, CX1 - CX0 - 0.4)
        txt = "Before I show it. Your drone tilts and speeds up toward the north. Where does the reading point?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(q), FadeIn(d_y), FadeIn(cap[2])] + [FadeIn(m) for m in cols], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        txt = ("Along the body's z axis. In an ideal drone, the only force except gravity is the thrust. So the reading is zero, "
               "zero, minus T over m, at any tilt. In our example, that is minus eleven point two two.")
        with self.S(txt, cite="Martin & Sarras 2016, §II, p. 2 (drag terms set to zero)") as t:
            T = self.sent_times(t, txt)
            self.play(GrowArrow(f_y), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(v_y), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Indicate(v_y, color=THR, scale_factor=1.1), run_time=1.2)

        key1 = Text("no tilt information in f", font_size=TX, color=THR).move_to([0, 2.55, 0])
        txt = ("So the reading carries no tilt information. It points up only on average, because a drone that holds "
               "its position has zero mean acceleration. Real rotors add small drag forces, which we ignore here.")
        with self.S(txt, cite="Martin & Sarras 2016, §I–II, pp. 1–2", tone="key") as t:
            self.play(FadeOut(q), FadeIn(key1), run_time=0.8)

    # ==================================================================
    # 5 · The complementary filter
    # ==================================================================
    def ch_filter(self):
        hd = self.heading("5 · The complementary filter")
        # step 1: rotate with the gyro; step 2: nudge toward the measured down
        c = np.array([-4.0, 1.4, 0])
        rad = 3.2
        ang_est = ValueTracker(-25.0)
        meas_ang = 0.0

        def ray(a, col, sw=7):
            return ok(arrow2(c, c + rad * dirv(-90 + a), col, sw, 0.24))
        est = always_redraw(lambda: ray(ang_est.get_value(), EST))
        meas = ray(meas_ang, THR)
        le = Text("predicted down", font_size=TS, color=EST).move_to([-4.6, 2.25, 0])
        lm = MathTex(r"-\mathbf f/|\mathbf f|", font_size=MS, color=THR).next_to(meas.get_end(), RIGHT, buff=0.3)
        hub = ok(Dot(c, radius=0.09, color=WHITE))
        s1 = Text("1 · gyro: rotate by ω Δt", font_size=TX, color=WHITE)
        s1.next_to([0.0, 2.0, 0], RIGHT, buff=0)
        s2 = VGroup(Text("2 · if |f| ≈ g: compare downs", font_size=TS, color=WHITE),
                    Tex(r"predicted: column 3 of $A(q)$", font_size=MS, color=EST),
                    Tex(r"rotate a fraction $k$ toward $-\mathbf f/|\mathbf f|$", font_size=MS, color=THR)).arrange(DOWN, aligned_edge=LEFT,
                                                                                         buff=0.3)
        s2.next_to([0.0, -0.5, 0], RIGHT, buff=0)
        txt = ("So how do you estimate the attitude? With a complementary filter. Each step, you first rotate the "
               "estimate with the gyro, by omega times delta t.")
        with self.S(txt, cite="M&C §6.2.2, p. 251, Eqs. (6.60)–(6.61); FBS §15.4, p. 15-23") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(hub)], rt=0.8)
            self.at(t, T[2][0])
            ang_est.set_value(-45.0)
            self.add(est)
            self.play(FadeIn(le), run_time=0.5)
            self.play(FadeIn(s1), ang_est.animate.set_value(-25.0), run_time=1.8)

        txt = ("Then, if the size of f is close to g, compare two down directions. The measured one, minus f over its "
               "length. And the predicted one, the third column of A of q. Rotate the estimate by a fraction k, "
               "toward the measurement.")
        with self.S(txt, cite="M&C §2.4, p. 27; course algorithm (gnc.h)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(s2[0]), run_time=0.9)
            self.at(t, T[1][0])
            self.play(GrowArrow(meas), FadeIn(lm), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(s2[1]), Indicate(le, color=EST), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(s2[2]), ang_est.animate.set_value(-25.0 * 0.6), run_time=1.6)

        # why the name: high pass + low pass = 1 (FBS Eq. 15.9)
        x0, x1, y0, y1 = -5.6, 0.4, -2.3, 1.6
        ax = plot_box(x0, x1, y0, y1)
        w = np.logspace(-2, 2, 200)
        g1 = 1 / np.sqrt(1 + w ** 2)
        g2 = w / np.sqrt(1 + w ** 2)
        assert np.allclose(1 / (1j * w + 1) + 1j * w / (1j * w + 1), 1.0)
        lw = np.log10(w)
        c_lo = curve(lw, g1, x0, x1, y0, y1, (-2, 2), (0, 1.1), THR, 6)
        c_hi = curve(lw, g2, x0, x1, y0, y1, (-2, 2), (0, 1.1), EST, 6)
        xl = Text("frequency (log)", font_size=TS, color=NC).move_to([(x0 + x1) / 2, y0 - 0.4, 0])
        l_lo = Text("accelerometer: low pass", font_size=TS, color=THR)
        l_hi = Text("integrated gyro: high pass", font_size=TS, color=EST)
        eqs = MathTex(r"\frac{1}{s+1} + \frac{s}{s+1} = 1", font_size=MS)
        side = VGroup(l_lo, l_hi, eqs).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        side.next_to([0.9, -0.2, 0], RIGHT, buff=0)
        txt = ("Why the name? The integrated gyro drifts, so it goes through a high pass filter. The accelerometer is "
               "noisy, but it does not drift. It goes through a low pass. And the two filters add to one.")
        with self.S(txt, cite="FBS §15.4, pp. 15-23–15-24, Eq. (15.9)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ax), FadeIn(xl)], keep=[hd], rt=1.0)
            self.play(Create(c_hi), FadeIn(l_hi), run_time=1.4)
            self.at(t, T[2][0])
            self.play(Create(c_lo), FadeIn(l_lo), run_time=1.4)
            self.at(t, T[4][0])
            self.play(Write(eqs), run_time=1.4)

        # decay (1 - k)^n
        x0, x1, y0, y1 = -5.6, 0.6, -2.3, 1.7
        ax2 = plot_box(x0, x1, y0, y1)
        cb = curve(N_DEC, DEC_BIG, x0, x1, y0, y1, (0, 150), (-0.12, 1.05), THR, 6)
        cs = curve(N_DEC, DEC_SMALL, x0, x1, y0, y1, (0, 150), (-0.12, 1.05), EST, 6)
        xl2 = Text("step n", font_size=TS, color=NC).move_to([x1 - 0.4, y0 - 0.4, 0])
        f2 = MathTex(r"e_n = (1-k)^n\, e_0", font_size=MT).move_to([3.6, 1.6, 0])
        lb = MathTex(r"k = 0.05", font_size=MS, color=THR).move_to([3.0, 0.3, 0])
        lsm = MathTex(r"k = 0.01", font_size=MS, color=EST).move_to([3.0, -0.6, 0])
        txt = ("Let's compute how fast a tilt error dies. With a fraction k per step, it shrinks like one minus k, to "
               "the power n. A larger k forgets the error faster.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ax2), FadeIn(xl2)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Write(f2), run_time=1.3)
            self.at(t, T[2][0])
            self.play(Create(cb), FadeIn(lb), run_time=1.3)
            self.play(Create(cs), FadeIn(lsm), run_time=1.3)

        # the trade-off, simulated in hover
        x0, x1 = -5.6, 5.9
        yc_a, yc_b, kk = 0.9, -1.6, 0.85 / CF_SCALE
        zero_a = dashed([x0, yc_a, 0], [x1, yc_a, 0], NC, 4)
        zero_b = dashed([x0, yc_b, 0], [x1, yc_b, 0], NC, 4)
        xs = np.linspace(x0, x1, len(CF_SMALL))
        tr_s = polyline([[x, yc_a + kk * v, 0] for x, v in zip(xs[::5], CF_SMALL[::5])], EST, 5)
        tr_b = polyline([[x, yc_b + kk * v, 0] for x, v in zip(xs[::5], CF_BIG[::5])], THR, 4)
        la = Text("small k: smooth, but the gyro bias leaks in", font_size=TS, color=EST).move_to([0, 2.3, 0])
        lb2 = Text("large k: bias held, but noisy", font_size=TS, color=THR).move_to([0, -0.25, 0])
        self.fitw(la, CX1 - CX0 - 0.4)
        z_l = Text("truth: level", font_size=TS, color=NC).move_to([4.9, -2.75, 0])
        txt = ("Here is the trade off, simulated in hover. A small k filters the accelerometer noise, and its false "
               "level hint. But it lets more gyro bias through. Derivation D four asks how much.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(zero_a), FadeIn(zero_b), FadeIn(z_l)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(tr_s), FadeIn(la), run_time=1.6)
            self.at(t, T[2][0])
            self.play(Create(tr_b), FadeIn(lb2), run_time=1.6)

        yaw = Text("yaw: no correction, drifts with the gyro bias", font_size=TS, color=GRV).move_to([0, -2.75, 0])
        yaw.move_to([0, -2.75, 0])
        txt = ("The yaw gets no correction at all. Gravity is one direction, and a turn about it changes nothing. So "
               "the yaw drifts with the gyro bias. That is fine for a short hover, not for a long flight.")
        with self.S(txt, cite="M&C §5.1, p. 184", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(FadeOut(z_l), FadeIn(yaw), run_time=0.9)

    # ==================================================================
    # 6 · Pass or fail
    # ==================================================================
    def ch_reqs(self):
        hd = self.heading("6 · Pass or fail")
        reqs = VGroup(
            VGroup(Text("R-HOVER", font_size=TX, color=THR, weight="BOLD"),
                   Tex(r"$|p_i - p_{ref,i}| \le 0.1$ m on each axis, $t \ge 3$ s", font_size=MS)
                   ).arrange(DOWN, aligned_edge=LEFT, buff=0.12),
            VGroup(Text("R-STEP", font_size=TX, color=THR, weight="BOLD"),
                   Text("1 m step: within 0.15 m in 3 s,", font_size=TS),
                   Text("overshoot ≤ 0.25 m", font_size=TS)).arrange(DOWN, aligned_edge=LEFT, buff=0.12),
            VGroup(Text("R-EST", font_size=TX, color=THR, weight="BOLD"),
                   Text("attitude estimate within 2° in hover", font_size=TS)).arrange(DOWN, aligned_edge=LEFT, buff=0.12),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.4)
        self.fitw(reqs, CX1 - CX0 - 1.0)
        reqs.move_to(center_of(CBOX))
        txt = ("A SIL run is useful only against requirements. Here are three. Hover within ten centimeters on each "
               "axis, after three seconds. A one meter step settles within fifteen centimeters in three seconds, with "
               "at most twenty five centimeters of overshoot. And in hover, the attitude estimate stays within two degrees "
               "of the truth.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 2][0] - 0.2))
                self.play(FadeIn(reqs[k], shift=0.2 * RIGHT), run_time=0.9)

        # one example run (a computed second-order response, not a SIL)
        x0, x1, y0, y1 = -5.6, 5.4, -2.6, 2.2
        xr, yr = (0, 6), (0, 1.4)

        def P(tt, yy):
            return np.array([x0 + (tt - xr[0]) / (xr[1] - xr[0]) * (x1 - x0),
                             y0 + (yy - yr[0]) / (yr[1] - yr[0]) * (y1 - y0), 0])
        ax = plot_box(x0, x1, y0, y1)
        band = ok(Polygon(P(3, 0.85), P(6, 0.85), P(6, 1.15), P(3, 1.15), stroke_width=0, fill_color=GREEN,
                          fill_opacity=0.22))
        bl = VGroup(dashed(P(3, 0.85), P(6, 0.85), TRU, 4), dashed(P(3, 1.15), P(6, 1.15), TRU, 4))
        lim = dashed(P(0, 1.25), P(6, 1.25), GRV, 4)
        t3 = dashed(P(3, 0), P(3, 1.38), NC, 4)
        t3l = MathTex(r"t = 3\ \mathrm s", font_size=MS, color=NC).next_to(P(3, 0), DOWN, buff=0.12)
        liml = Text("overshoot limit", font_size=TS, color=GRV).move_to(P(1.2, 1.25) + 0.3 * UP)
        cv = curve(T_ST, Y_ST, x0, x1, y0, y1, xr, yr, WHITE, 6)
        txt = "Time for a quick check. Here is one example step. Does it pass the step requirement?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(ax), FadeIn(band), FadeIn(bl), FadeIn(lim), FadeIn(t3), FadeIn(t3l), FadeIn(liml)],
                      keep=[hd], rt=1.0)
            self.play(Create(cv), run_time=max(1.5, t.remaining - 0.3))
        self.wait(QPAUSE)

        pk = ok(Dot(P(T_PK, Y_ST.max()), radius=0.11, color=GRV))
        r1 = Text(f"overshoot {OS_ST:.2f} m ≤ 0.25: ok", font_size=TS, color=TRU)
        r2 = Text(f"peak at {T_PK:.1f} s: {LATE:.2f} > 0.15 m", font_size=TS, color=GRV)
        r3 = Text("fails R-STEP", font_size=TX, color=GRV, weight="BOLD")
        res = VGroup(r1, r2, r3).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        res.next_to([0.35, -1.3, 0], RIGHT, buff=0)
        txt = ("No. The overshoot is fine, at zero point two one meters. But the peak comes after three seconds. So the "
               "run is still outside the band, and it fails.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(FadeIn(r1), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(pk, scale=1.5), FadeIn(r2), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(r3), run_time=0.8)
        key = Text("a requirement turns a plot into pass or fail", font_size=TX, color=THR).move_to([0, 2.5, 0])
        self.fitw(key, CX1 - CX0 - 0.6)
        with self.S("A requirement turns a plot into a pass or a fail.", tone="key") as t:
            self.play(FadeIn(key), run_time=0.8)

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
            self.fitw(mob, cw - 0.2)
            return mob.move_to([x0 + cw / 2, y0 + 0.35, 0])
        # 1: two worlds
        c = mid(0)
        W, lc, rc = self.worlds(c, s=0.4, labels=False)
        W.add(ok(arrow2(lc + np.array([0.2, -0.75, 0]), rc + np.array([-0.2, -0.75, 0]), THR, 5, 0.16)))
        out.append(VGroup(W, cap(0, Text("only sensors", font_size=TS))))
        # 2: the chain, fast at the bottom
        c = mid(1)
        chips = VGroup(*[ok(RoundedRectangle(width=1.6, height=0.28, corner_radius=0.06, stroke_color=col,
                                             stroke_width=4).move_to(c + np.array([-0.5, 0.75 - 0.38 * i, 0])))
                         for i, col in enumerate([WHITE, THR, WHITE, WHITE, THR])])
        sp = ok(arrow2(c + np.array([0.9, 0.8, 0]), c + np.array([0.9, -0.85, 0]), THR, 6, 0.2))
        out.append(VGroup(VGroup(chips, sp), cap(1, Text("inner loops faster", font_size=TS))))
        # 3: force triangle
        c = mid(2)
        o = c + np.array([-0.7, -0.85, 0])
        kk = 0.12
        g3 = VGroup(ok(arrow2(o, o + kk * np.array([MA_EX[0], -MA_EX[2], 0]), WHITE, 5, 0.16)),
                    ok(arrow2(o + kk * np.array([MA_EX[0], -MA_EX[2], 0]), o + kk * np.array([F_EX[0], -F_EX[2], 0]),
                              GRV, 5, 0.16)),
                    ok(arrow2(o, o + kk * np.array([F_EX[0], -F_EX[2], 0]), THR, 7, 0.2)))
        out.append(VGroup(g3, cap(2, Text("F sets T and tilt", font_size=TS))))
        # 4: tilted drone, f along the body
        c = mid(3) + np.array([0, -0.35, 0])
        upv = np.array([np.sin(TILT_EX * D2R), np.cos(TILT_EX * D2R), 0])
        g4 = VGroup(drone_side(c, s=0.6, ang=-TILT_EX * D2R), ok(arrow2(c + 0.2 * upv, c + 1.35 * upv, THR, 6, 0.2)))
        out.append(VGroup(g4, cap(3, Text("f: no tilt information", font_size=TS))))
        # 5: low pass + high pass
        c = mid(4)
        x0, x1, y0, y1 = c[0] - 1.6, c[0] + 1.6, c[1] - 0.8, c[1] + 0.8
        w = np.logspace(-2, 2, 80)
        g5 = VGroup(curve(np.log10(w), 1 / np.sqrt(1 + w ** 2), x0, x1, y0, y1, (-2, 2), (0, 1.1), THR, 5),
                    curve(np.log10(w), w / np.sqrt(1 + w ** 2), x0, x1, y0, y1, (-2, 2), (0, 1.1), EST, 5))
        out.append(VGroup(g5, cap(4, Text("low + high = 1", font_size=TS))))
        # 6: step with the band
        c = mid(5)
        x0, x1, y0, y1 = c[0] - 1.7, c[0] + 1.7, c[1] - 0.85, c[1] + 0.85

        def Pq(tt, yy):
            return np.array([x0 + tt / 6 * (x1 - x0), y0 + yy / 1.4 * (y1 - y0), 0])
        g6 = VGroup(ok(Polygon(Pq(3, 0.85), Pq(6, 0.85), Pq(6, 1.15), Pq(3, 1.15), stroke_width=0, fill_color=GREEN,
                               fill_opacity=0.25)),
                    curve(T_ST, Y_ST, x0, x1, y0, y1, (0, 6), (0, 1.4), WHITE, 5))
        out.append(VGroup(g6, cap(5, Text("pass or fail", font_size=TS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the six ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("Flight software sees sensors, never the truth. Inner loops are faster, and you tune from the "
               "inside out. One force vector sets the thrust and the tilt. The accelerometer of a flying quadrotor "
               "carries no tilt information. The complementary filter adds a high pass and a low pass that sum to "
               "one. And a requirement turns a run into a pass or a fail.")
        with self.S(txt, cite="NPO-30689; FBS pp. 15-19, 12-28, 15-24; M&C p. 79; Martin & Sarras 2016, p. 2",
                    tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][0], color=EST, scale_factor=1.05), run_time=0.9)
            for k in range(1, 6):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=EST),
                     Text("eight functions, then tune your gains", font_size=TX, color=GREY_B),
                     Text("gnclab check m10.L2", font_size=TX, color=GREY_B),
                     Text("derive D3 and D4 on paper", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        for k in (1, 2, 3):
            self.fitw(nxt[k], CX1 - CX0 - 0.3)
        txt = ("Next, open the lesson notebook. Write the eight functions, tune your gains, and run the lesson check. "
               "Derive D three and D four on paper.")
        with self.S(txt) as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
