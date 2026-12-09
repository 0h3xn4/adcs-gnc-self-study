"""m10.L3 - Flight code in C (animated lecture).

Built on the approved M01 lectures and M10 L2 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M10 L2):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy from the same values the narration uses
  (asserted below): a running sum with one NaN sample, the isfinite classes, a quarter turn written
  in place and through locals, a static-sum function called twice, a generic PI rate loop with
  saturation (with and without conditional integration as in Caparroz et al. 2026, Algorithm 2),
  a derivative term on the error and on the measurement, float32 spacing at one day, and a
  back-to-back comparison of three versions of one PI step on 2000 inputs;
- after every animation a layout check reports content outside the grid, text below the phone
  minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m10.py, lesson m10 L3): the lecture never shows or says the
first-order Taylor polynomial of 1/sqrt(s) (derivation D5, drill g_norm_newton) or the transfer
function of the integral path (derivation D6): it names D5 and D6 instead. It computes no step of
the contract's rate PID with numbers (drills g_pid_output, g_pid_integrator): the simulated loop is a
generic PI with the conditional integration of Caparroz et al. (integrate only while the output was
not saturated), not the contract's algorithm, and it shows no integrator or output value of one step.
It gives no general formula for float32 spacing (drill g_float_spacing): it shows only the one-day
example that the lesson states. It does not answer the notebook question on q (x) p for two 90 deg
rotations, the lesson's "Check yourself" questions as asked, or the lesson's question why
"unchanged" is safer than "reset". C code on screen is short and illustrative (a counter-example
with a static variable, a 2-D quarter turn written in place), never part of gnc.c.

Course conventions: as in lessons m10 L1-L3 (NED/FRD, q = q_BN scalar last); this lecture uses no
frame or sign convention beyond the names of the three functions that move to C.
Every cited narration block is listed in L3_flight_code_c.sources.md.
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
NC = GREY_B          # neutral captions, axes
TRU = GREEN          # correct, pass
EST = "#58c4dd"      # C flight code
THR = YELLOW         # highlights, rules, keys
GRV = RED            # failures, bad values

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
MOD = WHITE          # the Python design model
MONO = "DejaVu Sans Mono"

# chapter 1 quick check: a function with a static sum, called twice with the same input
_static = {"sum": 0.0}


def static_step(e):
    _static["sum"] += e
    return _static["sum"]


STATIC_OUT = [static_step(1.0), static_step(1.0)]
assert STATIC_OUT == [1.0, 2.0]          # same input, different output

# chapter 2: one NaN sample in a running sum
SAMPLES = np.array([0.20, 0.10, -0.10, np.nan, 0.30, 0.20])
RUNSUM = np.cumsum(SAMPLES)
assert np.allclose(RUNSUM[:3], [0.20, 0.30, 0.20]) and np.all(np.isnan(RUNSUM[3:]))

# chapter 2: isfinite classes (C99 N1256 7.12.3.2)
CLASSES = [("0", 0.0), ("subnormal", 5e-324), ("normal", 1.5), ("+∞", np.inf), ("−∞", -np.inf), ("NaN", np.nan)]
assert 0.0 < 5e-324 < np.finfo(float).tiny                      # a subnormal double
FIN = [bool(np.isfinite(v)) for _, v in CLASSES]
assert FIN == [True, True, True, False, False, False]

# chapter 2: a quarter turn of (1, 0), written in place and through locals
C90, S90 = 0.0, 1.0


def turn_inplace(x, y):
    x = C90 * x - S90 * y
    y = S90 * x + C90 * y          # reads the new x
    return x, y


def turn_locals(x, y):
    xn = C90 * x - S90 * y
    yn = S90 * x + C90 * y
    return xn, yn


assert turn_inplace(1.0, 0.0) == (0.0, 0.0)
assert turn_locals(1.0, 0.0) == (0.0, 1.0)

# chapter 3: a generic PI rate loop with output saturation (computed on screen).
# Plant: first-order rate response w' = (-w + B u)/TAU. Controller as Caparroz et al. 2026,
# Algorithm 1 without back-calculation; "clamped" = their Algorithm 2 (integrate only while the
# output was not saturated in the previous step). Not the contract's algorithm.
REF, KP, KI, UMAX, BP, TAU, DT = 1.5, 0.6, 6.0, 0.5, 4.0, 0.25, 0.004
T_STEP = 0.2


def rate_loop(clamp, tend=2.5):
    n = int(round(tend / DT))
    w = ui = esat = 0.0
    meas, refs, outs = [], [], []
    for k in range(n):
        r = REF if k * DT >= T_STEP - 1e-12 else 0.0
        e = r - w
        if not clamp or esat == 0.0:
            ui = ui + KI * DT * e
        uc = KP * e + ui
        us = min(max(uc, -UMAX), UMAX)
        esat = us - uc
        meas.append(w)
        refs.append(r)
        outs.append(us)
        w = w + DT * (-w + BP * us) / TAU
    return np.arange(n) * DT, np.array(meas), np.array(refs), np.array(outs)


T_RL, W_WIND, R_RL, U_WIND = rate_loop(False)
_, W_CLAMP, _, U_CLAMP = rate_loop(True)
OS_WIND = float(W_WIND.max() / REF - 1)
OS_CLAMP = float(W_CLAMP.max() / REF - 1)
assert round(100 * OS_WIND) == 25 and round(100 * OS_CLAMP) == 2
T_SIGN = float(T_RL[np.where(W_WIND > REF)[0][0]])                 # the error changes sign here
T_SATEND = float(T_RL[np.where(U_WIND >= UMAX - 1e-12)[0][-1]])    # last saturated sample
T_SATBEG = float(T_RL[np.where(U_WIND >= UMAX - 1e-12)[0][0]])
assert T_SATEND > T_SIGN + 0.3                                     # saturated long after the sign change
assert abs(W_WIND[-1] - REF) < 1e-3 and abs(W_CLAMP[-1] - REF) < 1e-3

# chapter 3: a derivative term on the error and on the measurement (same run, kd = 0.005)
KD = 0.005
E_CL = R_RL - W_CLAMP
D_ERR = np.r_[0.0, KD * np.diff(E_CL) / DT]
D_MEAS = np.r_[0.0, -KD * np.diff(W_CLAMP) / DT]
assert abs(D_ERR.max() - KD * REF / DT) < 1e-9                     # one-sample peak at the step
assert D_ERR.max() > 20 * np.abs(D_MEAS).max()

# chapter 4: float32 and float64 (Benner & Liu 2026, Table 1.1: t = 24 and 53 bits)
DIG32 = 24 * np.log10(2.0)
DIG64 = 53 * np.log10(2.0)
assert round(DIG32) == 7 and round(DIG64) == 16
assert np.finfo(np.float32).nmant + 1 == 24 and np.finfo(np.float64).nmant + 1 == 53
DAY = np.float32(86400.0)
SPACING = float(np.spacing(DAY))
assert SPACING == 2.0 ** -7 and f"{1000 * SPACING:.1f}" == "7.8"
assert DAY + np.float32(0.001) == DAY                              # absorption
assert np.float64(86400.0) + 0.001 != np.float64(86400.0)

# chapter 5: back-to-back, three versions of one PI step on the same 2000 inputs
N_B2B = 2000
_rng = np.random.default_rng(7)
_tb = np.arange(N_B2B) * DT
B2B_REF = np.where((_tb % 2.0) < 1.0, 1.5, -1.0)
B2B_MEAS = 1.2 * np.sin(2 * np.pi * 0.4 * _tb) + 0.05 * _rng.standard_normal(N_B2B)


def pi_run(dtype, order):
    f = dtype
    kp, ki, um, dt = f(KP), f(KI), f(UMAX), f(DT)
    ui = f(0)
    esat = f(0)
    out = []
    for w, r in zip(B2B_MEAS.astype(dtype), B2B_REF.astype(dtype)):
        e = r - w
        if esat == 0:
            ui = (ui + ki * dt * e) if order == 0 else (ui + ki * (e * dt))
        uc = kp * e + ui
        us = min(max(uc, -um), um)
        esat = us - uc
        out.append(us)
    return np.array(out, dtype=float)


_ref64 = pi_run(np.float64, 0)
DIFF_ORDER = float(np.abs(_ref64 - pi_run(np.float64, 1)).max())
DIFF_F32 = float(np.abs(_ref64 - pi_run(np.float32, 0)).max())
TOL = 1e-9
TOL_LOOSE = 1e-6
assert 0 < DIFF_ORDER < 1e-15 and round(np.log10(DIFF_ORDER)) == -16
assert 1e-8 < DIFF_F32 < 1e-6 and round(np.log10(DIFF_F32)) == -7
assert DIFF_ORDER < TOL < DIFF_F32 < TOL_LOOSE

# ----------------------------------------------------------------------------
# drawing helpers (as in M10 L2)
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


def plot_box(x0, x1, y0, y1, color=NC):
    """Two axes (left and bottom) of a small plot."""
    return VGroup(ok(Line([x0, y0, 0], [x1 + 0.1, y0, 0], color=color, stroke_width=4)),
                  ok(Line([x0, y0, 0], [x0, y1 + 0.1, 0], color=color, stroke_width=4)))


def curve(xs, ys, x0, x1, y0, y1, xr, yr, color, sw=5, opacity=1.0):
    X = x0 + (np.asarray(xs) - xr[0]) / (xr[1] - xr[0]) * (x1 - x0)
    Y = y0 + (np.asarray(ys) - yr[0]) / (yr[1] - yr[0]) * (y1 - y0)
    return polyline(np.stack([X, Y, np.zeros_like(X)], 1), color, sw, opacity)




def code(lines, fs=TS, color=WHITE):
    """Monospace code lines; leading spaces are kept as a shift (Text drops them)."""
    cw = Text("M" * 10, font=MONO, font_size=fs).width / 10
    rows = VGroup()
    for i, ln in enumerate(lines):
        n = len(ln) - len(ln.lstrip(" "))
        tx = Text(ln.strip() or ".", font=MONO, font_size=fs, color=color)
        if not ln.strip():
            tx.set_opacity(0)
        rows.add(tx)
    rows.arrange(DOWN, aligned_edge=LEFT, buff=0.2)
    for ln, tx in zip(lines, rows):
        n = len(ln) - len(ln.lstrip(" "))
        tx.shift(n * cw * RIGHT)
    return rows


def panel(mob, color=EST, pad=0.3):
    bg = RoundedRectangle(width=mob.width + 2 * pad, height=mob.height + 2 * pad, corner_radius=0.15,
                          stroke_color=color, stroke_width=4, fill_color="#13253d", fill_opacity=1).move_to(mob)
    bg.audit_ok = True
    return VGroup(bg, mob)


def cross_at(p, s=0.3, color=GRV, sw=8):
    p = np.asarray(p, float)
    return VGroup(ok(Line(p + s * (UL), p + s * (DR), color=color, stroke_width=sw)),
                  ok(Line(p + s * (DL), p + s * (UR), color=color, stroke_width=sw)))


def tick_at(p, s=0.3, color=TRU, sw=8):
    p = np.asarray(p, float)
    return polyline([p + s * np.array([-0.8, 0.0, 0]), p + s * np.array([-0.25, -0.6, 0]),
                     p + s * np.array([0.9, 0.7, 0])], color, sw)


class Lecture(LectureScene):
    lecture_id = "m10.L3"
    title = "Flight code in C"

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
        self.ch_rules()
        self.ch_inputs()
        self.ch_pid()
        self.ch_float()
        self.ch_b2b()
        self.ch_recap()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def worlds(self, c, s=1.0):
        """Plant (truth) | wall | flight software (as in M10 L2)."""
        w, h = 4.4 * s, 3.1 * s
        lc = c + np.array([-3.15 * s, 0, 0])
        rc = c + np.array([3.15 * s, 0, 0])
        lbox = ok(RoundedRectangle(width=w, height=h, corner_radius=0.15, stroke_color=TRU, stroke_width=5,
                                   fill_color="#132e25", fill_opacity=1).move_to(lc))
        rbox = ok(RoundedRectangle(width=w, height=h, corner_radius=0.15, stroke_color=EST, stroke_width=5,
                                   fill_color="#13253d", fill_opacity=1).move_to(rc))
        wall = ok(Rectangle(width=0.32 * s, height=h + 0.3 * s, stroke_color=NC, stroke_width=4, fill_color=GREY_D,
                            fill_opacity=1).move_to(c))
        return VGroup(lbox, rbox, wall), lc, rc

    def heap(self, x0, x1, y, h, sizes, holes, color=EST):
        """A memory bar with allocated blocks; the blocks in `holes` are freed (drawn empty)."""
        bar = ok(Rectangle(width=x1 - x0, height=h, stroke_color=NC, stroke_width=4).move_to([(x0 + x1) / 2, y, 0]))
        blocks = VGroup()
        x = x0
        for i, s in enumerate(sizes):
            b = ok(Rectangle(width=s - 0.06, height=h - 0.12, stroke_width=0, fill_color=color, fill_opacity=0.85)
                   .move_to([x + s / 2, y, 0]))
            blocks.add(b)
            x += s
        return bar, blocks

    def logaxis(self, x0, x1, y, lo=-18, hi=-4):
        def X(v):
            return x0 + (np.log10(v) - lo) / (hi - lo) * (x1 - x0)
        ax = ok(Line([x0, y, 0], [x1, y, 0], color=NC, stroke_width=4))
        ticks = VGroup()
        for p in range(lo, hi + 1, 2):
            ticks.add(ok(Line([X(10.0 ** p), y - 0.12, 0], [X(10.0 ** p), y + 0.12, 0], color=NC, stroke_width=4)))
            ticks.add(MathTex(rf"10^{{{p}}}", font_size=MS, color=NC).next_to([X(10.0 ** p), y - 0.12, 0], DOWN,
                                                                               buff=0.15))
        lab = Text("max |difference|", font_size=TS, color=NC).move_to([x0, y - 1.25, 0], aligned_edge=LEFT)
        return VGroup(ax, ticks, lab), X

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 10 · about 8 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(card, CX1 - CX0 - 0.6)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.mark_small(card[0])

        moon = ok(Circle(radius=0.9, color=GREY_B, stroke_width=5, fill_color="#3a4658", fill_opacity=1)
                  .move_to([-5.0, 1.55, 0]))
        orbit = ok(Ellipse(width=2.9, height=0.9, color=NC, stroke_width=4).move_to(moon).rotate(-0.25))
        sat = ok(Square(side_length=0.28, color=WHITE, fill_color=WHITE, fill_opacity=1, stroke_width=4)
                 .move_to(orbit.point_from_proportion(0.1)))
        name = VGroup(Text("LADEE (NASA)", font_size=36, color=WHITE, weight="BOLD"),
                      Text("model-based flight software", font_size=TS, color=NC)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        name.move_to([0.9, 1.55, 0])
        stages = VGroup(chip("Simulink models", MOD, w=4.1), chip("generated C", EST, w=3.6),
                        chip("in-the-loop tests", THR, w=3.9)).arrange(RIGHT, buff=0.4)
        stages.move_to([0, -1.25, 0])
        arrs = VGroup(*[ok(arrow2(stages[i].get_right() + 0.05 * RIGHT, stages[i + 1].get_left() + 0.05 * LEFT,
                                  NC, 5, 0.18)) for i in range(2)])
        cap = Text("processor and hardware in the loop", font_size=TS, color=NC).move_to([0, -2.5, 0])
        txt = ("Welcome to Module ten, lesson three. On NASA's Ladee mission, the core flight software began as models. "
               "A tool then generated C code from those models. That code was tested on real-time processors, and "
               "with hardware in the loop.")
        with self.S(txt, cite="Gundy-Burlet 2013, abstract, p. 1; §II, pp. 2–3") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, max(0.0, T[1][0] - 0.2))
            self.play(FadeOut(card), FadeIn(moon), FadeIn(orbit), FadeIn(sat), FadeIn(name), run_time=1.2)
            self.play(MoveAlongPath(sat, orbit), FadeIn(stages[0]), run_time=1.8, rate_func=linear)
            self.at(t, T[2][0])
            self.play(GrowArrow(arrs[0]), FadeIn(stages[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(GrowArrow(arrs[1]), FadeIn(stages[2]), FadeIn(cap), run_time=1.0)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("You are in Module ten, lesson three. In lesson two, you closed every loop on your PC. Today, three of "
               "its pieces move to C. In lesson four, you verify and validate the whole system.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[2], color=YELLOW, scale_factor=1.08), run_time=1.4)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[1], color=GREY_B, scale_factor=1.06), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[3], color=GREY_B, scale_factor=1.06), run_time=1.2)

        # recap of M10 L2 -------------------------------------------------------
        h_back = band_title("From lesson 2")
        th = self.l2_thumbs()
        txt = ("First, a short look back. The flight software sees only sensors, never the truth. The rate PID is "
               "the innermost loop, and the fastest. And the complementary filter rotates with the gyro, then nudges "
               "toward the accelerometer.")
        with self.S(txt, cite="lesson m10 L2; FBS Ex. 12.9, p. 12-28; FBS §15.4, p. 15-23") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Text("1 · write C flight functions:", font_size=TX),
            Text("     fixed-size data, no allocation", font_size=TX),
            Text("2 · build a rate PID that", font_size=TX),
            Text("     does not wind up", font_size=TX),
            Text("3 · test your C code against", font_size=TX),
            Text("     your Python model", font_size=TX),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.26)
        for k in (1, 3, 5):
            goals[k].shift(0.6 * RIGHT)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("This lecture gives you three skills. Write flight code in C, with arrays of known size, "
               "and no allocation. Build a rate PID that does not wind up. And test your C code against your Python model.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k, grp in enumerate((goals[0:2], goals[2:4], goals[4:6])):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(grp, shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["Rules with reasons", "Defensive inputs", "The rate PID", "Floating point",
                        "Back-to-back testing", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l2_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.2)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.45, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.4, 0])

        def two(a, b):
            return VGroup(Text(a, font_size=TS), Text(b, font_size=TS)).arrange(DOWN, buff=0.12)
        # 1: two worlds, sensors only
        c = mid(0)
        W, lc, rc = self.worlds(c, s=0.4)
        W.add(ok(arrow2(lc + np.array([0.2, -0.75, 0]), rc + np.array([-0.2, -0.75, 0]), THR, 5, 0.16)))
        out.append(VGroup(W, cap(0, two("sensors only,", "never the truth"))))
        # 2: three loops, the rate PID innermost
        c = mid(1)
        chips = VGroup(chip("position", WHITE, w=2.7, h=0.6, fs=TS), chip("attitude", WHITE, w=2.7, h=0.6, fs=TS),
                       chip("rate PID", THR, w=2.7, h=0.6, fs=TS)).arrange(DOWN, buff=0.35).move_to(c)
        arrs = VGroup(*[ok(arrow2(chips[i].get_bottom(), chips[i + 1].get_top(), NC, 5, 0.14)) for i in range(2)])
        out.append(VGroup(VGroup(chips, arrs), cap(1, two("rate PID: innermost,", "fastest loop"))))
        # 3: filter: rotate with the gyro, nudge toward the accelerometer
        c = mid(2) + np.array([0, 1.0, 0])
        hub = ok(Dot(c, radius=0.08, color=WHITE))
        r_est = ok(arrow2(c, c + 2.0 * dirv(-115), EST, 6, 0.2))
        r_meas = ok(arrow2(c, c + 2.0 * dirv(-90), THR, 6, 0.2))
        nud = ok(Arc(radius=1.3, start_angle=-115 * D2R, angle=15 * D2R, arc_center=c, color=WHITE, stroke_width=5)
                 .add_tip(tip_length=0.16))
        lg = Text("gyro", font_size=TS, color=EST).next_to(r_est.get_end(), LEFT, buff=0.12)
        la = Text("accel", font_size=TS, color=THR).next_to(r_meas.get_end(), RIGHT, buff=0.15)
        out.append(VGroup(VGroup(hub, r_est, r_meas, nud, lg, la), cap(2, two("gyro first,", "then an accel nudge"))))
        return out

    # ==================================================================
    # 1 · Rules with reasons
    # ==================================================================
    def ch_rules(self):
        hd = self.heading("1 · Rules with reasons")
        py = panel(VGroup(Text("Python", font_size=36, color=MOD, weight="BOLD"),
                          Text("design model", font_size=TS, color=NC)).arrange(DOWN, buff=0.15), MOD)
        cc = panel(VGroup(Text("C", font_size=36, color=EST, weight="BOLD"),
                          Text("flight code", font_size=TS, color=NC)).arrange(DOWN, buff=0.15), EST)
        py.move_to([-3.9, 1.6, 0])
        cc.move_to([3.9, 1.6, 0])
        mv = ok(arrow2(py.get_right() + 0.2 * RIGHT, cc.get_left() + 0.2 * LEFT, NC, 6, 0.24))
        pieces = VGroup(chip("quaternion product", EST, w=4.5, h=0.8, fs=TS), chip("filter step", EST, w=3.5, h=0.8, fs=TS),
                        chip("rate PID step", EST, w=3.7, h=0.8, fs=TS)).arrange(RIGHT, buff=0.3).move_to([0, -0.2, 0])
        contract = VGroup(Text("gnc.h, the contract:", font_size=TX, color=THR),
                          Text("types, return codes, exact algorithms", font_size=TX, color=WHITE)
                          ).arrange(RIGHT, buff=0.25).move_to([0, -1.7, 0])
        self.fitw(contract, CX1 - CX0 - 0.4)
        rd = Text("read it first, do not edit it", font_size=TS, color=NC).move_to([0, -2.6, 0])
        txt = ("Your Python functions are the design model. Easy to plot, easy to change. Now three pieces move into C code. "
               "The quaternion product, one filter step, and one rate PID step. The contract is a header file. "
               "It sets the types, the return codes, and the exact algorithms. Read it first, and do not edit it.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(py)], rt=1.0)
            self.at(t, T[2][0])
            self.play(GrowArrow(mv), FadeIn(cc), run_time=1.1)
            self.at(t, T[3][0])
            self.play(LaggedStart(*[FadeIn(p, shift=0.2 * UP) for p in pieces], lag_ratio=0.5), run_time=2.0)
            self.at(t, T[4][0])
            self.play(FadeIn(contract[0]), run_time=0.8)
            self.at(t, T[5][0])
            self.play(FadeIn(contract[1]), run_time=0.9)
            self.at(t, T[6][0])
            self.play(FadeIn(rd), run_time=0.8)

        eq = Text("=  ?", font_size=56, color=THR).next_to(mv, UP, buff=0.2)
        txt = "The real question is this. Does the C code do exactly what the model does?"
        with self.S(txt) as t:
            self.play(FadeIn(eq), run_time=0.8)
            self.play(Indicate(eq, color=THR, scale_factor=1.25), run_time=1.2)

        # rule one: no dynamic memory allocation
        x0, x1, yb, hb = -5.6, 5.6, 1.3, 0.8
        sizes = [1.4, 0.9, 1.6, 1.0, 1.8, 1.2, 1.4]
        holes = [1, 3, 5]
        sizes = [v * (x1 - x0) / sum(sizes) for v in sizes]          # the blocks fill the whole bar
        assert abs(sum(sizes) - (x1 - x0)) < 1e-9 and max(sizes[i] for i in holes) < 1.8   # no hole fits the request
        holes = [1, 3, 5]
        bar, blocks = self.heap(x0, x1, yb, hb, sizes, holes)
        hl = Text("heap memory", font_size=TS, color=NC).next_to(bar, UP, buff=0.15).align_to(bar, LEFT)
        req = ok(Rectangle(width=1.8, height=hb - 0.12, stroke_color=GRV, stroke_width=5, fill_color=GRV,
                           fill_opacity=0.3)).move_to([2.6, -0.2, 0])
        reql = Text("new request", font_size=TS, color=GRV).next_to(req, LEFT, buff=0.3)
        nofit = cross_at(req.get_center(), 0.3)
        tim = Text("allocation time varies", font_size=TS, color=WHITE).move_to([-3.2, -1.25, 0])
        boot = Text("or: allocate at start-up only", font_size=TS, color=TRU).move_to([3.0, -1.25, 0])
        rules = VGroup(Text("MISRA C: Dir 4.12, Rule 21.3", font_size=TS, color=THR),
                       Text("Power of Ten, rule 3: not after initialization", font_size=TS, color=THR)
                       ).arrange(DOWN, buff=0.2).move_to([0, -2.4, 0])
        self.fitw(rules, CX1 - CX0 - 0.4)
        txt = ("Rule one. No dynamic memory allocation. Over a long run, free memory can split into small pieces, "
               "until a request no longer fits. And the time an allocation takes can vary. The Misra guidelines forbid "
               "it. The Power of Ten rules from JPL forbid it after initialization. Allocation only at start-up is one "
               "way out. Then the memory check runs once, with the other start-up self tests.")
        with self.S(txt, cite="Bagnara et al. 2021, §III-G, pp. 7–8 (JSF start-up rule); Holzmann P10, Rule 3, pp. 2–3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(bar), FadeIn(hl)], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(LaggedStart(*[FadeIn(b) for b in blocks], lag_ratio=0.3), run_time=1.6)
            self.play(*[blocks[i].animate.set_fill(opacity=0.0) for i in holes], run_time=1.2)
            self.play(FadeIn(req), FadeIn(reql), run_time=0.8)
            self.play(Create(nofit), run_time=0.7)
            self.at(t, T[3][0])
            self.play(FadeIn(tim), run_time=0.8)
            self.at(t, T[4][0])
            self.play(FadeIn(rules[0]), run_time=0.8)
            self.at(t, T[5][0])
            self.play(FadeIn(rules[1]), run_time=0.8)
            self.at(t, T[6][0])
            self.play(FadeIn(boot), run_time=0.8)

        # rule two: no recursion, bounded loops
        lim_y = 0.9
        frames = VGroup()
        for i in range(7):
            col = GRV if i >= 6 else EST
            fr = VGroup(ok(Rectangle(width=2.8, height=0.5, stroke_color=col, stroke_width=4, fill_color="#13253d",
                                     fill_opacity=1)),
                        Text("filter()", font=MONO, font_size=TS, color=col))
            fr[1].move_to(fr[0])
            fr.move_to([-3.6, -2.65 + 0.6 * i, 0])
            frames.add(fr)
        limit = dashed([-5.6, lim_y, 0], [-1.6, lim_y, 0], GRV, 5)
        liml = Text("stack limit", font_size=TS, color=GRV).next_to([-1.6, lim_y, 0], RIGHT, buff=0.2)
        selfc = Text("calls itself", font_size=TS, color=NC).move_to([-3.6, 2.45, 0])
        loop = panel(code(["for (i = 0; i < 4; i++)"], fs=TS), EST).move_to([3.2, -0.25, 0])
        loopl = Text("a fixed upper bound", font_size=TS, color=TRU).next_to(loop, DOWN, buff=0.25)
        r2 = VGroup(Text("MISRA C: Rule 17.2", font_size=TS, color=THR),
                    Text("Power of Ten, rules 1 and 2", font_size=TS, color=THR)).arrange(DOWN, buff=0.2)
        r2.move_to([3.2, -2.1, 0])
        txt = ("Rule two. No recursion. A function that calls itself, directly or indirectly, makes the largest stack "
               "hard to bound. And a stack overflow can be catastrophic. Without recursion, the call graph has no "
               "cycles, so a tool can bound the stack. Power of Ten also asks for a fixed upper bound on every loop.")
        with self.S(txt, cite="Bagnara et al. 2021, §III-G, p. 8; Holzmann P10, Rules 1–3, pp. 2–3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(frames[0]), FadeIn(selfc), FadeIn(limit)], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(LaggedStart(*[FadeIn(f, shift=0.2 * UP) for f in frames[1:6]], lag_ratio=0.5), run_time=2.2)
            self.play(FadeIn(liml), run_time=0.6)
            self.at(t, T[3][0])
            self.play(FadeIn(frames[6], shift=0.2 * UP), Flash(frames[6], color=GRV), run_time=1.0)
            self.play(FadeIn(r2[0]), run_time=0.7)
            self.at(t, T[4][0])
            self.play(Indicate(frames[0:6], color=TRU, scale_factor=1.03), run_time=1.2)
            self.at(t, T[5][0])
            self.play(FadeIn(loop), FadeIn(loopl), FadeIn(r2[1]), run_time=1.0)

        # the course rules: caller-owned state, status, never NaN/Inf
        fn = chip("rate PID step", EST, w=3.6, h=1.0)
        fn.move_to([1.8, 1.0, 0])
        st = panel(code(["gnc_pid_state_t", "  integrator", "  last measurement"], fs=TS), THR).move_to([-3.6, 1.0, 0])
        own = Text("owned by the caller", font_size=TS, color=THR).next_to(st, UP, buff=0.2)
        a_in = ok(arrow2(st.get_right() + np.array([0.1, 0.25, 0]), fn.get_left() + np.array([-0.1, 0.25, 0]), THR, 5, 0.18))
        a_out = ok(arrow2(fn.get_left() + np.array([-0.1, -0.25, 0]), st.get_right() + np.array([0.1, -0.25, 0]), THR, 5, 0.18))
        nog = Text("no global, no static data", font_size=TS, color=WHITE).move_to([0, -0.9, 0])
        stat = ok(arrow2(fn.get_bottom() + 0.05 * DOWN, fn.get_bottom() + 1.0 * DOWN, EST, 5, 0.18))
        statl = Text("status: result or fallback?", font_size=TS, color=EST).move_to([1.8, -1.9, 0])
        nan = Text("never output NaN or ±Inf", font_size=TS, color=GRV).move_to([0, -2.7, 0])
        txt = ("The other rules come from this course's contract. No global or static data in your algorithms. The "
               "memory of the PID lives in a state struct that the caller owns. Every function returns a status, so "
               "the caller knows when an output is only a fallback. And no output is ever not a number, or infinity.")
        with self.S(txt, cite="course contract (lesson m10 L3); Holzmann P10, Rule 7, p. 4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(fn)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(nog), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(st), FadeIn(own), run_time=1.0)
            self.play(GrowArrow(a_in), GrowArrow(a_out), run_time=1.0)
            self.at(t, T[3][0])
            self.play(GrowArrow(stat), FadeIn(statl), run_time=1.0)
            self.at(t, T[4][0])
            self.play(FadeIn(nan), run_time=0.8)

        # quick check: a static sum
        src = code(["double step(double e) {", "    static double sum = 0.0;", "    sum += e;", "    return sum;", "}"],
                   fs=TS)
        box = panel(src, EST).move_to([-2.8, 0.2, 0])
        q = Text("which rule does it break?", font_size=TX, color=WHITE).move_to([0, 2.45, 0])
        txt = "Time for a quick check. This function compiles without a warning. Which rule does it break?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(box), FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(QPAUSE)

        bad = ok(SurroundingRectangle(src[1], color=GRV, stroke_width=5, buff=0.08))
        calls = VGroup(Text(f"step(1.0) → {STATIC_OUT[0]:.1f}", font=MONO, font_size=TS, color=WHITE),
                       Text(f"step(1.0) → {STATIC_OUT[1]:.1f}", font=MONO, font_size=TS, color=GRV)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to([3.9, 0.2, 0])
        mv2 = Text("→ move it into the state struct", font_size=TS, color=THR).move_to([0, -2.4, 0])
        txt = ("The culprit is the static sum. Its hidden memory survives between calls, so the same input gives a "
               "different output. Move that memory into a state struct that the caller owns.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(Create(bad), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(calls[0]), run_time=0.8)
            self.play(FadeIn(calls[1]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(mv2), run_time=0.9)
        key = Text("fixed memory, no recursion, caller-owned state", font_size=TX, color=THR).move_to([0, -2.4, 0])
        self.fitw(key, CX1 - CX0 - 0.4)
        with self.S("Fixed memory, no recursion, and state that the caller owns.", tone="key") as t:
            self.play(FadeOut(mv2), FadeIn(key), run_time=0.8)

    # ==================================================================
    # 2 · Defensive inputs
    # ==================================================================
    def ch_inputs(self):
        hd = self.heading("2 · Defensive inputs")
        fn = chip("filter step", EST, w=3.4, h=1.0).move_to([2.6, 0.3, 0])
        s1 = ok(arrow2([-4.2, 1.0, 0], fn.get_left() + np.array([-0.1, 0.35, 0]), THR, 6, 0.22))
        s2 = ok(arrow2([-4.2, -0.4, 0], fn.get_left() + np.array([-0.1, -0.35, 0]), THR, 6, 0.22))
        n1 = chip("NaN", GRV, w=1.6, h=0.75).move_to([-5.4, 1.0, 0])
        n2 = MathTex(r"\Delta t = 0", font_size=MS, color=GRV).move_to([-5.4, -0.4, 0])
        surv = Text("must survive both", font_size=TX, color=WHITE).move_to([0, -2.2, 0])
        txt = ("Suppose one sensor sample arrives as not a number. Or a timer glitch gives a time step of zero. Your "
               "code must survive both.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(fn), FadeIn(n1), GrowArrow(s1)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(n2), GrowArrow(s2), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(surv), run_time=0.8)

        # one NaN in a running sum
        w, h = 1.75, 0.8
        xs = [-5.4 + w / 2 + i * (w + 0.2) for i in range(6)]
        rows_y = (1.3, -0.6)
        lab_s = Text("sample", font_size=TS, color=NC).move_to([-5.4 + 0.75, rows_y[0] + 0.85, 0])
        lab_r = Text("running sum", font_size=TS, color=NC).move_to([-5.4 + 1.3, rows_y[1] + 0.85, 0])
        sbox = VGroup(*[ok(Rectangle(width=w, height=h, stroke_color=NC, stroke_width=4).move_to([x, rows_y[0], 0])) for x in xs])
        rbox = VGroup(*[ok(Rectangle(width=w, height=h, stroke_color=NC, stroke_width=4).move_to([x, rows_y[1], 0])) for x in xs])

        def fmt(v):
            return "NaN" if np.isnan(v) else f"{v:.2f}".replace("-", "−")
        svals = VGroup(*[Text(fmt(v), font_size=TX, color=GRV if np.isnan(v) else WHITE).move_to(b)
                         for v, b in zip(SAMPLES, sbox)])
        rvals = VGroup(*[Text(fmt(v), font_size=TX, color=GRV if np.isnan(v) else WHITE).move_to(b)
                         for v, b in zip(RUNSUM, rbox)])
        txt = "Before I show it. What does one bad sample do to a running sum?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(sbox), FadeIn(svals), FadeIn(lab_s), FadeIn(rbox), FadeIn(lab_r)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        never = Text("it never washes out", font_size=TX, color=GRV).move_to([0, -2.3, 0])
        txt = ("Let's compute it. The sum is fine until the bad sample. From then on, every result is not a number. "
               "It never washes out.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[FadeIn(rvals[i]) for i in range(3)], lag_ratio=0.6), run_time=1.6)
            self.at(t, T[2][0])
            self.play(Indicate(svals[3], color=GRV, scale_factor=1.2), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(rvals[i]) for i in range(3, 6)], lag_ratio=0.6), run_time=1.6)
            self.at(t, T[3][0])
            self.play(FadeIn(never), run_time=0.8)

        # isfinite
        top = Text("isfinite(x)  in C99 <math.h>", font_size=TX, color=EST).move_to([0, 2.2, 0])
        wds, gap = [1.4, 2.6, 2.1, 1.6, 1.6, 1.6], 0.3
        tot = sum(wds) + 5 * gap
        xs = [-tot / 2 + sum(wds[:i]) + i * gap + wds[i] / 2 for i in range(6)]
        chips6 = VGroup(*[chip(n, TRU if f else GRV, w=wd, h=0.85, fs=TS).move_to([x, 0.6, 0])
                          for (n, _), f, x, wd in zip(CLASSES, FIN, xs, wds)])
        marks = VGroup(*[(tick_at if f else cross_at)([x, -0.75, 0], 0.32) for f, x in zip(FIN, xs)])
        tl = Text("true", font_size=TX, color=TRU).move_to([xs[1], -1.65, 0])
        fl = Text("false", font_size=TX, color=GRV).move_to([xs[4], -1.65, 0])
        chk = Text("so: check every input", font_size=TX, color=WHITE).move_to([0, -2.6, 0])
        txt = ("So check every input. C ninety nine has a macro that tests whether a value is finite. It is true only for zero, subnormal and "
               "normal values. It is false for infinity, and for not a number.")
        with self.S(txt, cite="ISO/IEC 9899:TC3 (N1256), §7.12.3.2, p. 216") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(chk)], keep=[hd], rt=0.9)
            self.at(t, T[1][0])
            self.play(FadeIn(top), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(chips6[0:3]), run_time=0.9)
            self.play(Create(marks[0]), Create(marks[1]), Create(marks[2]), FadeIn(tl), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(chips6[3:6]), run_time=0.9)
            self.play(Create(marks[3]), Create(marks[4]), Create(marks[5]), FadeIn(fl), run_time=1.0)

        # what the contract says
        rows = VGroup(
            VGroup(Text("zero-length q", font_size=TX, color=WHITE),
                   Text("→ identity, GNC_ERR_BAD_INPUT", font_size=TS, color=EST)).arrange(DOWN, aligned_edge=LEFT, buff=0.1),
            VGroup(Text("accel sample fails the gate", font_size=TX, color=WHITE),
                   Text("→ not used, not an error", font_size=TS, color=EST)).arrange(DOWN, aligned_edge=LEFT, buff=0.1),
            VGroup(Text("PID gets bad input", font_size=TX, color=WHITE),
                   Text("→ state unchanged, zero torque", font_size=TS, color=EST)).arrange(DOWN, aligned_edge=LEFT, buff=0.1),
            Text("D5: renormalise without a square root", font_size=TS, color=THR),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.32)
        self.fitw(rows, CX1 - CX0 - 0.6)
        rows.move_to(center_of(CBOX))
        txt = ("The contract says what to do next. A zero length quaternion cannot be normalized, so return the "
               "identity and a bad input code. When an accelerometer sample fails the gate, you skip it. That is not an error. On bad "
               "input, the PID keeps its state unchanged and outputs zero torque. And derivation D five shows a way to "
               "renormalize without a square root.")
        txt, txt_d5 = txt.rsplit(" And derivation", 1)
        txt_d5 = "Derivation" + txt_d5
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([], keep=[hd], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(rows[0]), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(rows[1]), run_time=0.9)
            self.at(t, T[4][0])
            self.play(FadeIn(rows[2]), run_time=0.9)
        with self.S(txt_d5) as t:
            self.play(FadeIn(rows[3]), run_time=0.9)

        # aliasing: a quarter turn written in place
        src = code(["x = c*x - s*y;", "y = s*x + c*y;"], fs=TX)
        box = panel(src, EST).move_to([-3.4, 1.7, 0])
        given = VGroup(MathTex(r"c = 0,\ s = 1", font_size=MS), MathTex(r"(x, y) = (1, 0)", font_size=MS)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).next_to(box, DOWN, buff=0.35).align_to(box, LEFT)
        o = np.array([3.2, -0.9, 0])
        sc = 2.2
        axx = ok(Line(o + 0.3 * LEFT, o + (sc + 0.5) * RIGHT, color=NC, stroke_width=4))
        axy = ok(Line(o + 0.3 * DOWN, o + (sc + 0.5) * UP, color=NC, stroke_width=4))
        v0 = ok(arrow2(o, o + sc * RIGHT, EST, 7, 0.26))
        tgt = dashed(o, o + sc * UP, TRU, 6)
        tgtl = Text("expected", font_size=TS, color=TRU).next_to(o + sc * UP, LEFT, buff=0.25)
        txt = ("One more trap is aliasing. The output may share memory with an input. These two lines turn the vector "
               "one, zero by a quarter turn, in place.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(axx), GrowArrow(v0)], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(box), FadeIn(given), run_time=1.0)
            self.play(Create(tgt), FadeIn(tgtl), run_time=1.0)
        with self.S("Before I show it. What comes out?", tone="question") as t:
            self.play(Indicate(box, color=THR, scale_factor=1.04), run_time=1.0)
        self.wait(PAUSE)

        xi, yi = turn_inplace(1.0, 0.0)
        xl, yl = turn_locals(1.0, 0.0)
        hl1 = ok(SurroundingRectangle(src[0], color=THR, stroke_width=5, buff=0.08))
        hl2 = ok(SurroundingRectangle(src[1], color=THR, stroke_width=5, buff=0.08))
        r1 = MathTex(rf"x = {xi:.0f}", font_size=MS, color=THR).next_to(box, RIGHT, buff=0.3).align_to(src[0], UP)
        r2 = MathTex(rf"y = {abs(yi):.0f}", font_size=MS, color=GRV).next_to(r1, DOWN, buff=0.25).align_to(r1, LEFT)
        dot = ok(Dot(o + sc * np.array([xi, yi, 0]), radius=0.14, color=GRV))
        fix = panel(code(["xn = c*x - s*y;", "yn = s*x + c*y;", "x = xn;  y = yn;"], fs=TS), TRU)
        fix.move_to([-3.4, -1.8, 0])
        v1 = ok(arrow2(o, o + sc * np.array([xl, yl, 0]), TRU, 7, 0.26))
        txt = ("Zero, zero. The first line overwrites x. The second line then reads the new x. The fix is simple. "
               "Compute into local variables first, then copy. Your quaternion product must work this way too, even "
               "when its output is one of its inputs.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(Transform(v0, dot), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Create(hl1), FadeIn(r1), run_time=0.9)
            self.at(t, T[2][0])
            self.play(ReplacementTransform(hl1, hl2), FadeIn(r2), run_time=0.9)
            self.at(t, T[4][0])
            self.play(FadeOut(given), FadeIn(fix), run_time=1.0)
            self.play(GrowArrow(v1), run_time=1.0)
        key = Text("check every input; never overwrite what you still read", font_size=TX, color=THR)
        self.fitw(key, CX1 - CX0 - 0.4)
        key.move_to([0, 2.45, 0])
        with self.S("Check every input. And never overwrite a value you still need to read.", tone="key") as t:
            self.play(FadeOut(box), FadeOut(hl2), FadeOut(r1), FadeOut(r2), FadeIn(key), run_time=0.8)

    # ==================================================================
    # 3 · The rate PID
    # ==================================================================
    def rl_plot(self):
        x0, x1, y0, y1 = -5.6, 5.6, -2.0, 1.9
        xr, yr = (0.0, 2.5), (0.0, 2.0)

        def P(tt, yy):
            return np.array([x0 + (tt - xr[0]) / (xr[1] - xr[0]) * (x1 - x0),
                             y0 + (yy - yr[0]) / (yr[1] - yr[0]) * (y1 - y0), 0])
        ax = plot_box(x0, x1, y0, y1)
        ref = polyline([P(0, 0), P(T_STEP, 0), P(T_STEP, REF), P(2.5, REF)], NC, 4)
        refl = Text("rate command", font_size=TS, color=NC).move_to(P(2.05, REF) + 0.35 * DOWN)
        tl = Text("time", font_size=TS, color=NC).move_to(P(2.35, 0) + 0.35 * DOWN)
        yl = MathTex(r"\omega", font_size=MS, color=WHITE).next_to(P(0, 1.9), RIGHT, buff=0.2)
        return P, VGroup(ax, ref, refl, tl, yl), (x0, x1, y0, y1, xr, yr)

    def ch_pid(self):
        hd = self.heading("3 · The rate PID")
        # saturation characteristic and a growing integral
        c = np.array([-3.4, 0.2, 0])
        sat = polyline([c + np.array([-2.0, -1.0, 0]), c + np.array([-1.0, -1.0, 0]), c + np.array([1.0, 1.0, 0]),
                        c + np.array([2.0, 1.0, 0])], EST, 7)
        sax = VGroup(ok(Line(c + 2.3 * LEFT, c + 2.3 * RIGHT, color=NC, stroke_width=4)),
                     ok(Line(c + 1.6 * DOWN, c + 1.6 * UP, color=NC, stroke_width=4)))
        satl = Text("output limit", font_size=TS, color=EST).move_to(c + np.array([0, 2.05, 0]))
        motor = Text("motors have limits", font_size=TX, color=WHITE).move_to(c + np.array([0, -2.3, 0]))
        open_l = Text("loop broken: open loop", font_size=TX, color=GRV).move_to([3.0, 1.9, 0])
        ib = ok(Rectangle(width=0.9, height=0.4, stroke_width=0, fill_color=THR, fill_opacity=0.9))
        ib.move_to([3.0, -2.5, 0], aligned_edge=DOWN)
        iframe = ok(Rectangle(width=1.2, height=2.9, stroke_color=NC, stroke_width=4).move_to([3.0, -1.15, 0]))
        il = Text("integral term", font_size=TS, color=THR).next_to(iframe, UP, buff=0.2)
        txt = ("Now the rate PID. Your motors have limits. When the output sits at a limit, the loop is broken, and the "
               "system runs open loop. But the integral term keeps growing, because the error is still there.")
        with self.S(txt, cite="FBS §11.4, p. 11-15") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(sax)], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(sat), FadeIn(satl), FadeIn(motor), run_time=1.3)
            self.at(t, T[2][0])
            self.play(FadeIn(open_l), run_time=0.9)
            self.at(t, T[3][0])
            self.play(FadeIn(iframe), FadeIn(ib), FadeIn(il), run_time=0.8)
            self.play(ib.animate.stretch_to_fit_height(2.7, about_edge=DOWN), run_time=2.0)

        P, base, (x0, x1, y0, y1, xr, yr) = self.rl_plot()
        txt = "Before I show it. What happens after the error changes sign?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(base)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        cw = curve(T_RL, W_WIND, x0, x1, y0, y1, xr, yr, GRV, 6)
        satbar = ok(Rectangle(width=P(T_SATEND, 0)[0] - P(T_SATBEG, 0)[0], height=0.22, stroke_width=0,
                              fill_color=GRV, fill_opacity=0.8))
        satbar.move_to([(P(T_SATBEG, 0)[0] + P(T_SATEND, 0)[0]) / 2, y0 - 0.55, 0])
        satl = Text("output at its limit", font_size=TS, color=GRV).next_to(satbar, RIGHT, buff=0.3)
        sgn = dashed(P(T_SIGN, 0), P(T_SIGN, 1.95), THR, 4)
        sgnl = Text("error changes sign", font_size=TS, color=THR).next_to(P(T_SIGN, 0.35), RIGHT, buff=0.2)
        osl = Text(f"overshoot {round(100 * OS_WIND)} %", font_size=TX, color=GRV)
        osl.move_to(P(1.9, 1.95))
        txt = ("Let's simulate a simple rate loop. The output stays saturated long after the error has changed sign. "
               "The rate overshoots by twenty five percent. This is integrator windup.")
        with self.S(txt, cite="FBS §11.4, p. 11-15") as t:
            T = self.sent_times(t, txt)
            self.play(Create(cw), run_time=2.0)
            self.at(t, T[1][0])
            self.play(Create(sgn), FadeIn(sgnl), run_time=1.0)
            self.play(FadeIn(satbar), FadeIn(satl), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(osl), run_time=0.9)

        cc = curve(T_RL, W_CLAMP, x0, x1, y0, y1, xr, yr, TRU, 6)
        csl = Text(f"clamped: {round(100 * OS_CLAMP)} %", font_size=TX, color=TRU)
        csl.next_to(osl, DOWN, buff=0.2).align_to(osl, LEFT)
        ctr = VGroup(Text("your contract: stop only", font_size=TS, color=EST),
                     Text("when the error pushes", font_size=TS, color=EST),
                     Text("further into the limit", font_size=TS, color=EST)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        self.fitw(ctr, 5.4)
        ctr.move_to(P(1.75, 0.55))
        txt = ("One common cure is conditional integration, also called integrator clamping. Here, the integrator "
               "stops while the output is saturated. The overshoot drops to two percent. Your contract stops it only "
               "when the output would saturate, and the error pushes further into the limit.")
        with self.S(txt, cite="Caparroz et al. 2026, §3, p. 8; Algorithm 2, p. 11; lesson m10 L3") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(satbar), FadeOut(satl), FadeOut(sgn), FadeOut(sgnl), run_time=0.8)
            self.at(t, T[1][0])
            self.play(Create(cc), run_time=2.0)
            self.at(t, T[2][0])
            self.play(FadeIn(csl), run_time=0.9)
            self.at(t, T[3][0])
            self.play(FadeIn(ctr), run_time=1.0)

        txt = "Put plainly, do not let the integrator charge up while the motors cannot respond anyway."
        with self.S(txt, tone="plain") as t:
            self.play(Indicate(cc, color=TRU, scale_factor=1.02), run_time=1.4)

        # derivative on the measurement (FBS Eq. 11.15, gamma = 0)
        eq = MathTex(r"u = k_p(\beta r - y) + k_i\!\int_0^t (r - y)\,d\tau", r"+\,k_d\Big(", r"\gamma\,\frac{dr}{dt}",
                     r"-\frac{dy}{dt}\Big)", font_size=MS)
        self.fitw(eq, CX1 - CX0 - 0.4)
        eq.move_to([0, 2.1, 0])
        g0 = MathTex(r"\gamma = 0", font_size=MS, color=THR).move_to([-4.4, 0.8, 0])
        g0l = Text("D acts on the measurement only", font_size=TS, color=THR).next_to(g0, RIGHT, buff=0.4)
        px0, px1, py0, py1 = -5.6, 0.4, -2.7, 0.2
        pax = plot_box(px0, px1, py0, py1)
        dr = (D_MEAS.min() - 0.1, D_ERR.max() * 1.05)
        c_err = curve(T_RL, D_ERR, px0, px1, py0, py1, xr, dr, GRV, 5)
        c_meas = curve(T_RL, D_MEAS, px0, px1, py0, py1, xr, dr, TRU, 6)
        le = Text("D on the error", font_size=TS, color=GRV)
        lm = Text("D on the measurement", font_size=TS, color=TRU)
        d6 = VGroup(Text("D6: transfer function", font_size=TS, color=EST),
                    Text("of the integral path", font_size=TS, color=EST)).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        side = VGroup(le, lm, d6).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        self.fitw(side, CX1 - px1 - 0.6)
        side.next_to([px1 + 0.4, -1.2, 0], RIGHT, buff=0)
        txt = ("One more detail. The PID takes the derivative of the measurement, not of the error. In the Feedback "
               "Systems book, that is a setpoint weight gamma of zero. A step in the command then causes no large peak "
               "in the control signal. Derivation D six asks for the transfer function of the integral path.")
        with self.S(txt, cite="FBS §11.5, p. 11-20, Eq. (11.15)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(eq)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Indicate(eq[3], color=THR, scale_factor=1.12), run_time=1.2)
            self.play(FadeIn(g0), FadeIn(g0l), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(pax), Create(c_err), FadeIn(le), run_time=1.4)
            self.play(Create(c_meas), FadeIn(lm), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(d6), run_time=0.9)
        key = Text("limit the output, and stop the windup", font_size=TX, color=THR).move_to([0, 0.8, 0])
        txt = "Limit the output, and stop the integrator from winding up."
        with self.S(txt, cite="FBS §11.4, p. 11-15; Caparroz et al. 2026, §3, p. 8", tone="key") as t:
            self.play(FadeOut(g0), FadeOut(g0l), FadeIn(key), run_time=0.8)

    # ==================================================================
    # 4 · Floating point
    # ==================================================================
    def ch_float(self):
        hd = self.heading("4 · Floating point")
        cwid = 0.215
        x0 = -5.95

        def bits(n, y, color):
            return VGroup(*[ok(Rectangle(width=cwid - 0.05, height=0.5, stroke_width=0, fill_color=color, fill_opacity=0.9)
                               .move_to([x0 + cwid * (i + 0.5), y, 0])) for i in range(n)])
        b32 = bits(24, 1.1, THR)
        b64 = bits(53, -1.2, EST)
        l32 = Text(f"float: 24-bit significand, about {round(DIG32)} digits", font_size=TS, color=THR)
        l32.next_to([x0, 1.1 + 0.25, 0], UP, buff=0.2).align_to([x0, 0, 0], LEFT)
        l64 = Text(f"double: 53 bits, about {round(DIG64)} digits", font_size=TS, color=EST)
        l64.next_to([x0, -1.2 + 0.25, 0], UP, buff=0.2).align_to([x0, 0, 0], LEFT)
        dl = Text("your contract: double", font_size=TS, color=NC).move_to([0, -2.5, 0])
        txt = ("Your contract uses double. If your target only computes fast in float, know the cost. A float keeps "
               "twenty four bits of precision. That is about seven decimal digits. A double keeps fifty three bits, "
               "about sixteen digits.")
        with self.S(txt, cite="Benner & Liu 2026, Table 1.1, p. 3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(dl)], rt=1.0)
            self.at(t, T[2][0])
            self.play(LaggedStart(*[FadeIn(b) for b in b32], lag_ratio=0.1), run_time=1.4)
            self.play(FadeIn(l32), run_time=0.8)
            self.at(t, T[4][0])
            self.play(LaggedStart(*[FadeIn(b) for b in b64], lag_ratio=0.05), run_time=1.6)
            self.play(FadeIn(l64), run_time=0.8)

        ctr = VGroup(Text("flight time counter, float seconds", font_size=TX, color=WHITE),
                     MathTex(r"t = 86400\ \mathrm{s}\ \ (\text{one day})", font_size=MS, color=THR),
                     MathTex(r"t + 0.001\ \mathrm{s} = \ ?", font_size=MS, color=THR)
                     ).arrange(DOWN, buff=0.35).move_to([0, 1.2, 0])
        txt = ("Here is a trap for you. A flight time counter in float seconds has run for one day. What happens when you "
               "add one millisecond?")
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(ctr)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        # number line around one day, float32 neighbours
        yl = -1.0
        sp = 6.0
        x_day = -3.0

        def X(k):
            return x_day + sp * k
        line = ok(Line([-6.2, yl, 0], [6.2, yl, 0], color=NC, stroke_width=4))
        ticks = VGroup(*[ok(Line([X(k), yl - 0.22, 0], [X(k), yl + 0.22, 0], color=WHITE, stroke_width=5))
                         for k in (0, 1)])
        dayl = MathTex(r"86400", font_size=MS, color=WHITE).next_to([X(0), yl - 0.22, 0], DOWN, buff=0.15).shift(1.0 * LEFT)
        br = BraceBetweenPoints([X(0), yl - 0.3, 0], [X(1), yl - 0.3, 0], direction=DOWN, color=EST)
        br.audit_ok = True
        brl = Text(f"{1000 * SPACING:.1f} ms", font_size=TX, color=EST).next_to(br, DOWN, buff=0.15)
        step = ok(arrow2([X(0), yl + 0.9, 0], [X(0) + sp * 0.001 / SPACING, yl + 0.9, 0], THR, 6, 0.16))
        stepl = Text("+1 ms", font_size=TS, color=THR).next_to(step, UP, buff=0.15)
        back = ok(CurvedArrow(np.array([X(0) + sp * 0.001 / SPACING + 0.1, yl + 0.8, 0]), np.array([X(0) + 0.2, yl + 0.4, 0]),
                              angle=-1.6, color=GRV, stroke_width=5))
        res = Text("86400 + 0.001 → 86400   (float)", font_size=TX, color=GRV).move_to([0, -2.75, 0])
        self.fitw(res, CX1 - CX0 - 0.4)
        txt = ("Let's compute it. After a day, neighboring floats are seven point eight milliseconds apart. So one "
               "millisecond rounds away, and you get the same number back. This is called absorption.")
        with self.S(txt, cite="Bagnara et al. 2021b, §1.3, p. 6, Def. 1") as t:
            T = self.sent_times(t, txt)
            self.play(ctr.animate.shift(0.45 * UP), FadeIn(line), FadeIn(ticks), FadeIn(dayl), run_time=1.0)
            self.at(t, T[1][0])
            self.play(GrowFromCenter(br), FadeIn(brl), run_time=1.0)
            self.at(t, T[2][0])
            self.play(GrowArrow(step), FadeIn(stepl), run_time=0.9)
            self.play(Create(back), run_time=0.9)
            self.play(FadeIn(res), run_time=0.8)

        ms_day = 86_400_000
        assert ms_day + 1 == 86_400_001
        tick = Text("integer ticks: 86400000 ms + 1 = 86400001 ms", font=MONO, font_size=TS, color=TRU)
        self.fitw(tick, CX1 - CX0 - 0.4)
        tick.move_to([0, -2.75, 0])
        with self.S("Keep time in integer ticks, never in float seconds.", cite="lesson m10 L3 (course rule)",
                    tone="key") as t:
            self.play(FadeOut(res), FadeIn(tick), run_time=0.8)

    # ==================================================================
    # 5 · Back-to-back testing
    # ==================================================================
    def ch_b2b(self):
        hd = self.heading("5 · Back-to-back testing")
        idx = int(np.argmax(np.abs(_ref64 - pi_run(np.float64, 1)) > 0))
        a_v = _ref64[idx]
        b_v = pi_run(np.float64, 1)[idx]
        assert a_v != b_v

        def num(v):
            return f"{v:.17f}"
        sa, sb = num(b_v), num(a_v)
        k = next(i for i, (p, q_) in enumerate(zip(sa, sb)) if p != q_)

        def digits(s, color, hl):
            g = VGroup(Text(s[:k], font=MONO, font_size=TS, color=color),
                       Text(s[k:], font=MONO, font_size=TS, color=hl)).arrange(RIGHT, buff=0.02)
            return g
        inp = chip("same inputs", WHITE, w=3.2, h=0.9).move_to([-4.85, 0.4, 0])
        rows = VGroup(
            VGroup(Text("A, run 1", font_size=TS, color=EST), digits(sa, WHITE, WHITE)),
            VGroup(Text("A, run 2", font_size=TS, color=EST), digits(sa, WHITE, TRU)),
            VGroup(Text("B", font_size=TS, color=MOD), digits(sb, WHITE, GRV)),
        )
        ys = [1.6, 0.4, -0.8]
        for r, y in zip(rows, ys):
            r[0].move_to([-2.2, y, 0], aligned_edge=LEFT)
            r[1].next_to([-0.4, y, 0], RIGHT, buff=0)
        arrs = VGroup(*[ok(arrow2(inp.get_right() + 0.05 * RIGHT, [-2.45, y, 0], NC, 5, 0.16)) for y in ys])
        illus = Text("illustration in double: B regroups one product", font_size=TS, color=MOD).move_to([0, -1.55, 0])
        self.fitw(illus, CX1 - CX0 - 0.4)
        why = VGroup(Text("compilers may rearrange floating-point work", font_size=TS, color=NC),
                     Text("math libraries give few guarantees", font_size=TS, color=NC)).arrange(DOWN, buff=0.15)
        why.move_to([0, -2.5, 0])
        self.fitw(why, CX1 - CX0 - 0.4)
        txt = ("Two runs of the same C code, with the same inputs, must give bit identical results. But your C code and "
               "your Python model will usually not agree to the last bit. Compilers may rearrange floating point work, "
               "and math libraries give few guarantees.")
        with self.S(txt, cite="lesson m10 L3; Bagnara et al. 2021b, §1, p. 2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(inp)], rt=1.0)
            self.play(GrowArrow(arrs[0]), FadeIn(rows[0]), run_time=0.9)
            self.play(GrowArrow(arrs[1]), FadeIn(rows[1]), run_time=0.9)
            self.at(t, T[1][0])
            self.play(GrowArrow(arrs[2]), FadeIn(rows[2]), FadeIn(illus), run_time=1.0)
            self.play(Indicate(rows[2][1][1], color=GRV, scale_factor=1.3), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(why), run_time=1.0)

        ax, X = self.logaxis(-5.6, 5.6, -0.3)
        ya = -0.3
        d1 = ok(Dot([X(DIFF_ORDER), ya, 0], radius=0.16, color=EST))
        d2 = ok(Dot([X(DIFF_F32), ya, 0], radius=0.16, color=GRV))
        m1, e1 = f"{DIFF_ORDER:.1e}".split("e")
        m2, e2 = f"{DIFF_F32:.1e}".split("e")
        l1 = VGroup(Text("order changed", font_size=TS, color=EST),
                    MathTex(rf"{m1}\times10^{{{int(e1)}}}", font_size=MS, color=EST)).arrange(DOWN, buff=0.12)
        l1.next_to(d1, UP, buff=0.35)
        l2 = VGroup(Text("float version", font_size=TS, color=GRV),
                    MathTex(rf"{m2}\times10^{{{int(e2)}}}", font_size=MS, color=GRV)).arrange(DOWN, buff=0.12)
        l2.next_to(d2, UP, buff=0.35)
        l2.set_x((X(TOL) + X(TOL_LOOSE)) / 2 + 0.05)
        assert l2.get_left()[0] > X(TOL) + 0.1 and l2.get_right()[0] < X(TOL_LOOSE) - 0.1, (l2.get_left(), l2.get_right())
        n2k = Text(f"{N_B2B} inputs, one controller step, three versions", font_size=TS, color=NC).move_to([0, 2.45, 0])
        self.fitw(n2k, CX1 - CX0 - 0.4)
        txt = ("Let's compute it. Feed the same long input sequence into two versions of one controller step. Change "
               "only the order of one multiplication. The outputs differ by about ten to the minus sixteen. Now run it "
               "in float. The difference grows to about ten to the minus seven.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ax), FadeIn(n2k)], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(d1, scale=1.5), FadeIn(l1), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(d2, scale=1.5), FadeIn(l2), run_time=1.0)

        tl = ok(Line([X(TOL), ya - 0.2, 0], [X(TOL), ya + 2.6, 0], color=TRU, stroke_width=6))
        tll = MathTex(r"\text{tolerance } 10^{-9}", font_size=MS, color=TRU).next_to(tl, DOWN, buff=0.15)
        tll.shift(0.1 * DOWN)
        tll.move_to([X(TOL), ya - 1.35, 0])
        pz = Text("pass", font_size=TX, color=TRU).move_to([X(TOL) - 1.0, 2.2, 0])
        fz = Text("fail", font_size=TX, color=GRV).move_to([X(TOL) + 1.0, 2.2, 0])
        txt = ("So back to back tests need a tolerance. Too loose, and it hides real bugs. Too tight, and it fails on "
               "round off. The grader uses ten to the minus nine, in double. It also treats every compiler warning as "
               "a failure, as rule ten of Power of Ten asks.")
        with self.S(txt, cite="lesson m10 L3; Holzmann P10, Rule 10, p. 5") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(n2k), Create(tl), run_time=1.0)
            self.play(FadeIn(pz), FadeIn(fz), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(tll), run_time=0.9)

        # LADEE: the same spirit
        stages = VGroup(chip("generated C", EST, w=3.4), chip("PIL test bed", WHITE, w=3.4),
                        chip("HIL test bed", THR, w=3.4)).arrange(RIGHT, buff=0.6).move_to([0, 1.2, 0])
        pilhil = VGroup(Text("PIL: processor in the loop", font_size=TS, color=NC),
                        Text("HIL: hardware in the loop", font_size=TS, color=NC)).arrange(DOWN, buff=0.12)
        pilhil.move_to([0, -0.05, 0])
        sa_ = VGroup(*[ok(arrow2(stages[i].get_right() + 0.04 * RIGHT, stages[i + 1].get_left() + 0.04 * LEFT, NC, 5, 0.16))
                       for i in range(2)])
        reg = chip("unit tests kept as a regression suite", TRU, w=8.6, h=0.95).move_to([0, -1.75, 0])
        loopb = ok(CurvedArrow(reg.get_left() + 0.1 * LEFT, stages[0].get_bottom() + 0.1 * DOWN, angle=-1.2, color=TRU,
                               stroke_width=5))
        lad = Text("LADEE", font_size=TX, color=WHITE, weight="BOLD").move_to([0, 2.45, 0])
        txt = ("Real projects test in the same spirit. Ladee tested its generated C code in processor in the loop and "
               "hardware in the loop test beds. And it kept its unit tests as a permanent regression suite.")
        with self.S(txt, cite="Gundy-Burlet 2013, abstract, p. 1; §V, pp. 4–5; §VI, p. 5") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(lad), FadeIn(stages[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(sa_[0]), FadeIn(stages[1]), run_time=0.9)
            self.play(GrowArrow(sa_[1]), FadeIn(stages[2]), FadeIn(pilhil), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(reg), Create(loopb), run_time=1.2)

        # quick check: a loose tolerance
        ax2, _ = self.logaxis(-5.6, 5.6, -0.3)
        d1b, d2b = d1.copy(), d2.copy()
        l1b, l2b = l1.copy(), l2.copy()
        tl2 = ok(Line([X(TOL_LOOSE), ya - 0.2, 0], [X(TOL_LOOSE), ya + 2.6, 0], color=THR, stroke_width=6))
        tll2 = MathTex(r"\text{tolerance } 10^{-6}", font_size=MS, color=THR).move_to([X(TOL_LOOSE) - 0.6, ya - 1.35, 0])
        txt = "Time for a quick check. Someone loosens the tolerance to ten to the minus six. What slips through?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(ax2), FadeIn(d1b), FadeIn(d2b), FadeIn(l1b), FadeIn(l2b), Create(tl2), FadeIn(tll2)],
                      keep=[hd], rt=1.2)
        self.wait(QPAUSE)

        zone = ok(Rectangle(width=X(TOL_LOOSE) - (-5.6), height=0.7, stroke_width=0, fill_color=TRU, fill_opacity=0.18)
                  .move_to([(-5.6 + X(TOL_LOOSE)) / 2, ya, 0]))
        pz2 = Text("passes", font_size=TX, color=TRU).move_to([X(TOL_LOOSE) - 1.4, 2.2, 0])
        txt = "It is the float version. Its error now falls below the line. So the test lets a real bug through."
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(d2b, color=GRV, scale_factor=1.6), Indicate(l2b, color=GRV), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(zone), FadeIn(pz2), run_time=1.0)
        key = Text("tolerance: between round-off and real bugs", font_size=TX, color=THR).move_to([0, 2.45, 0])
        self.fitw(key, CX1 - CX0 - 0.4)
        txt = ("So the question from the start has a precise answer. The C code matches the model, within a tolerance "
               "that you chose with care. Choose it between round off and real bugs.")
        with self.S(txt, cite="lesson m10 L3", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(tl2, color=THR, scale_factor=1.05), run_time=1.4)
            self.at(t, T[2][0])
            self.play(FadeOut(pz2), FadeIn(key), run_time=0.8)

    # ==================================================================
    # Recap
    # ==================================================================
    def thumbs(self):
        cw = (CX1 - CX0) / 3
        ch = (CY1 - CY0) / 2
        cells = [(CX0 + cw * i, CY1 - ch) for i in range(3)] + [(CX0 + cw * (i + 0.5), CY1 - 2 * ch) for i in range(2)]
        out = []

        def mid(i):
            x0, y0 = cells[i]
            return np.array([x0 + cw / 2, y0 + 0.85 + (ch - 1.0) / 2, 0])

        def cap(i, mob):
            x0, y0 = cells[i]
            self.fitw(mob, cw - 0.2)
            return mob.move_to([x0 + cw / 2, y0 + 0.35, 0])
        # 1: heap with holes and a crossed request
        c = mid(0)
        bar, blocks = self.heap(c[0] - 1.9, c[0] + 1.9, c[1] + 0.35, 0.45, [0.9, 0.6, 1.0, 0.5, 0.8], [1, 3])
        for i in (1, 3):
            blocks[i].set_fill(opacity=0.0)
        g1 = VGroup(bar, blocks, cross_at(c + np.array([0, -0.45, 0]), 0.22))
        out.append(VGroup(g1, cap(0, VGroup(Text("no allocation,", font_size=TS), Text("no recursion", font_size=TS)).arrange(DOWN, buff=0.1))))
        # 2: running sum turning NaN
        c = mid(1)
        g2 = VGroup()
        for i, (s_, col) in enumerate([("0.2", WHITE), ("NaN", GRV), ("NaN", GRV)]):
            b = ok(Rectangle(width=1.15, height=0.6, stroke_color=NC, stroke_width=4).move_to(c + np.array([(i - 1) * 1.25, 0, 0])))
            g2.add(b, Text(s_, font_size=TS, color=col).move_to(b))
        out.append(VGroup(g2, cap(1, Text("check every input", font_size=TS))))
        # 3: windup curves
        c = mid(2)
        x0, x1, y0, y1 = c[0] - 1.8, c[0] + 1.8, c[1] - 0.8, c[1] + 0.8
        g3 = VGroup(curve(T_RL[::5], W_WIND[::5], x0, x1, y0, y1, (0, 2.5), (0, 2.0), GRV, 5),
                    curve(T_RL[::5], W_CLAMP[::5], x0, x1, y0, y1, (0, 2.5), (0, 2.0), TRU, 5))
        out.append(VGroup(g3, cap(2, Text("stop the windup", font_size=TS))))
        # 4: number line with an absorbed step
        c = mid(3)
        g4 = VGroup(ok(Line(c + 1.9 * LEFT, c + 1.9 * RIGHT, color=NC, stroke_width=4)),
                    *[ok(Line(c + np.array([x, -0.18, 0]), c + np.array([x, 0.18, 0]), color=WHITE, stroke_width=5))
                      for x in (-1.5, 0.0, 1.5)],
                    ok(arrow2(c + np.array([0, 0.45, 0]), c + np.array([0.3, 0.45, 0]), THR, 5, 0.12)),
                    cross_at(c + np.array([0.15, -0.55, 0]), 0.18))
        out.append(VGroup(g4, cap(3, Text("integer ticks", font_size=TS))))
        # 5: log axis with two dots and the tolerance line
        c = mid(4)
        g5 = VGroup(ok(Line(c + 1.9 * LEFT, c + 1.9 * RIGHT, color=NC, stroke_width=4)),
                    ok(Dot(c + np.array([-1.2, 0, 0]), radius=0.12, color=EST)),
                    ok(Dot(c + np.array([1.1, 0, 0]), radius=0.12, color=GRV)),
                    ok(Line(c + np.array([0.4, -0.6, 0]), c + np.array([0.4, 0.6, 0]), color=TRU, stroke_width=6)))
        out.append(VGroup(g5, cap(4, Text("a tolerance", font_size=TS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("Fixed memory, no recursion, and state that the caller owns. Check every input, and compute into locals. "
               "Stop the integrator from winding up. Count time in integer ticks. And test C against Python, with a "
               "tolerance between round off and real bugs.")
        with self.S(txt, cite="Bagnara 2021 §III-G; P10; N1256 §7.12.3.2; FBS §11.4; Bagnara 2021b §1", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][0], color=EST, scale_factor=1.05), run_time=0.9)
            for k in range(1, 5):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=EST),
                     Text("implement gnc.c against gnc.h", font_size=TX, color=GREY_B),
                     Text("gnclab check m10.L3", font_size=TX, color=GREY_B),
                     Text("derive D5 and D6 on paper", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        for k in (1, 2, 3):
            self.fitw(nxt[k], CX1 - CX0 - 0.3)
        txt = ("Next, open the lesson notebook. Implement every function in the C file against the header, and run the "
               "lesson check. Derive D five and D six on paper.")
        with self.S(txt) as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
