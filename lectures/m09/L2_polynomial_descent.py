"""m09.L2 - Powered descent: polynomial (E-guidance) laws (animated lecture).

Built on the approved M01 lectures and M04 L1 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M06):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy from the same values the narration uses
  (asserted below): ZEM and ZEV of the example, the minimum-energy profile (solved
  NUMERICALLY as a minimum-norm problem on 2000 thrust samples, never with the closed form),
  the feedback flights, the open-loop miss, the gain growth, the delta-v search;
- trajectory pictures use one scale for both axes; sketches are captioned as such;
- after every animation a layout check reports content outside the grid, text below the
  phone minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m09.py, lesson m09 L2): the lecture does not show or say the two
gains of the E-guidance law (derivation D3) and the code below does not contain them either:
the command is the first sample of a numerically solved minimum-norm profile. It does not show
the Apollo command (derivation D4; the quadratic profile is solved numerically from its three
conditions), no numeric command value at the start or at the end of a profile (drills
m09.e-guidance), no delta-v of an affine profile in closed form and no hover delta-v exercise
(drills m09.descent-dv), and no result of the notebook's thrust-bias experiment. The
acceleration axes of the profile plots carry no numbers. It names D3, D4, the notebook and
"gnclab check m09.L2" instead.

Course conventions (lesson m09 L2): landing-site frame, axis 3 up (here a vertical plane:
downrange x and altitude h), flat ground, uniform gravity g = [0, -1.62] m/s^2, point mass,
r'' = a + g with a the thrust acceleration (Malyuta Survey Eq. 59b), t_go = t_f - t,
ZEM = r_f - (r + v t_go + g t_go^2/2), ZEV = v_f - (v + g t_go) (Eqs. 61a-61b),
J = 1/2 int |a|^2, delta-v = int |a| dt. Every cited narration block is listed in
L2_polynomial_descent.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np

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


def center_of(box):
    return np.array([(box[0] + box[1]) / 2, (box[2] + box[3]) / 2, 0.0])


# colours (one meaning each, the whole lecture)
LC = WHITE                        # lander, planned path (E-guidance)
AC = YELLOW                       # thrust acceleration, delta-v, highlights
GC = RED                          # gravity; limits; the open-loop miss
ZMC = GREEN                       # ZEM
ZVC = ORANGE                      # ZEV
AXC = "#58c4dd"                   # downrange component of a (the course's BLUE accent)
AHC = YELLOW                      # vertical component of a
APC = GREEN                       # Apollo (quadratic) profile
GROUND = "#6b5b45"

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
G_MOON = 4902.799e9 / 1738.0e3 ** 2           # Vallado Table D-3, p. 1041: mu and equatorial radius of the Moon
assert f"{G_MOON:.2f}" == "1.62"
G = np.array([0.0, -1.62])                     # lesson value, [downrange, up]
R0 = np.array([2000.0, 1500.0])               # example: 2 km downrange, 1.5 km up
V0 = np.array([-60.0, -40.0])                 # 60 m/s toward the site, sinking at 40 m/s
RF = np.zeros(2)
VF = np.zeros(2)
TF = 50.0                                      # example flight time (chapters 1-4)


def zem_zev(r, v, T):
    """Malyuta Survey Eqs. (61a)-(61b)."""
    return RF - (r + v * T + 0.5 * G * T ** 2), VF - (v + G * T)


def plan(r, v, T, N=2000):
    """Minimum-energy thrust profile, solved numerically: N piecewise-constant samples a_k that
    meet r(T) = r_f and v(T) = v_f exactly, with the smallest sum of |a_k|^2 dt (minimum norm).
    The two constraints per axis are linear in a_k; their right-hand sides are ZEV and ZEM.
    No closed-form gain appears here (derivation D3)."""
    dt = T / N
    tm = (np.arange(N) + 0.5) * dt
    zem, zev = zem_zev(r, v, T)
    M = np.vstack([np.full(N, dt), dt * (T - tm)])
    A = M.T @ np.linalg.solve(M @ M.T, np.vstack([zev, zem]))
    return tm, A, dt


def line_fit(tm, A):
    return np.polyfit(tm, A, 1)                # columns: axes


def at(c, t):
    return np.array([np.polyval(c[:, j], t) for j in range(c.shape[1])])


def command_now(r, v, T, N=400):
    tm, A, dt = plan(r, v, T, N)
    return A[0] - (A[1] - A[0]) / 2            # value at t = 0 of the (affine) samples


def prop(r, v, a, dt):
    w = a + G
    return r + v * dt + 0.5 * w * dt ** 2, v + w * dt


# chapter 1: ZEM and ZEV of the example
ZEM0, ZEV0 = zem_zev(R0, V0, TF)
R_COAST = R0 + V0 * TF + 0.5 * G * TF ** 2
assert np.allclose(ZEM0, [1000.0, 2525.0]) and np.allclose(ZEV0, [60.0, 121.0])
assert np.allclose(R_COAST, [-1000.0, -2525.0])                 # 1 km past the site, 2.5 km below it

# chapter 2: the numerical plan meets the targets and is a straight line in time
TM, AS, DTS = plan(R0, V0, TF)
_r, _v = R0.copy(), V0.copy()
for _a in AS:
    _r, _v = prop(_r, _v, _a, DTS)
assert np.allclose(_r, RF, atol=1e-6) and np.allclose(_v, VF, atol=1e-6)
CL = line_fit(TM, AS)
assert np.abs(at(CL, TM).T - AS).max() < 1e-9                    # affine (Malyuta p. 32)
A_START, A_END = at(CL, 0.0), at(CL, TF)
TILT_E = np.degrees(np.arctan2(A_END[0], A_END[1]))
assert 30 < TILT_E < 37                                         # final thrust tilted ~34 deg (free)


def path_of(c, T, n=201):
    """Position along an affine thrust profile c (exact double integral of a + g)."""
    ts = np.linspace(0, T, n)
    out = []
    for t in ts:
        # r(t) = r0 + v0 t + g t^2/2 + c0 t^2/2 + c1 t^3/6 (c = polyfit [c1; c0])
        out.append(R0 + V0 * t + 0.5 * G * t ** 2 + 0.5 * c[1] * t ** 2 + c[0] * t ** 3 / 6)
    return np.array(out)


PLAN_PTS = path_of(CL, TF)
assert np.allclose(PLAN_PTS[-1], RF, atol=1e-3)                 # reaches the target (sample error 1e-4 m)
assert PLAN_PTS[:, 1].min() > -1e-3 and PLAN_PTS[:, 0].min() > -1e-3   # stays above ground, never passes the site
COAST_PTS = np.array([R0 + V0 * t + 0.5 * G * t ** 2 for t in np.linspace(0, TF, 201)])
assert np.allclose(COAST_PTS[-1], R_COAST)

# check case of the lesson: at rest on the target, g = 0 -> ZEM = ZEV = 0 -> zero command
assert np.allclose(RF - (RF + 0 * TF), 0) and np.allclose(VF - (VF + 0 * TF), 0)

# chapter 3: feedback flights (re-plan every 0.1 s from the current state)
DT = 0.1
NSTEP = int(round(TF / DT))
T_KICK, DV_KICK = 20.0, np.array([5.0, 0.0])                     # a 5 m/s velocity error at t = 20 s


def fly(kick=False, feedback=True):
    r, v = R0.copy(), V0.copy()
    cmds, path = [], [r.copy()]
    for k in range(NSTEP):
        t = k * DT
        if kick and abs(t - T_KICK) < 1e-9:
            v = v + DV_KICK
        a = command_now(r, v, TF - t) if feedback else at(CL, t + DT / 2)
        cmds.append(a)
        r, v = prop(r, v, a, DT)
        path.append(r.copy())
    return np.array(cmds), np.array(path), r, v


FB_CMD, FB_PATH, FB_R, FB_V = fly()
PLAN_AT_K = np.array([at(CL, k * DT) for k in range(NSTEP)])
assert np.abs(FB_CMD - PLAN_AT_K).max() < 0.03                   # on the plan: the same command
assert np.linalg.norm(FB_R) < 1e-3 and np.linalg.norm(FB_V) < 1e-3
KB_CMD, KB_PATH, KB_R, KB_V = fly(kick=True)
OL_CMD, OL_PATH, OL_R, OL_V = fly(kick=True, feedback=False)
assert np.linalg.norm(KB_R) < 1e-3 and np.linalg.norm(KB_V) < 1e-3   # feedback lands on the target
MISS = np.linalg.norm(OL_R)
assert abs(MISS - 150.0) < 0.5 and f"{MISS:.0f}" == "150"         # open-loop replay misses by 150 m
GAIN_RATIO = (1 / 10.0 ** 2) / (1 / 50.0 ** 2)
assert abs(GAIN_RATIO - 25) < 1e-12

# chapter 4: Apollo-style quadratic profile with a final thrust acceleration a_f = -1.2 g
KAPPA = 1.2                                                      # Everett & Iyer p. 3: a_Tf = -kappa g, kappa >= 1
AF = -KAPPA * G


def quad_plan(T, af, N=4000):
    """a(t) = c0 + c1 t + c2 t^2 per axis with v(T) = v_f, r(T) = r_f, a(T) = af: the three
    conditions are imposed numerically (midpoint sums of the basis functions)."""
    dt = T / N
    tm = (np.arange(N) + 0.5) * dt
    B = np.vstack([np.ones(N), tm, tm ** 2])
    zem, zev = zem_zev(R0, V0, T)
    Mx = np.vstack([B.sum(1) * dt, (B * (T - tm)).sum(1) * dt, [1.0, T, T ** 2]])
    C = np.linalg.solve(Mx, np.vstack([zev, zem, af]))
    return C                                                     # rows c0, c1, c2; columns axes


CQ = quad_plan(TF, AF)
TQ = np.linspace(0, TF, 201)
AQ = np.array([CQ[0] + CQ[1] * t + CQ[2] * t ** 2 for t in TQ])
assert np.allclose(AQ[-1], AF, atol=1e-9)
TILT_A = np.degrees(np.arctan2(AQ[-1][0], AQ[-1][1]))
assert abs(TILT_A) < 1e-6                                        # upright at the end

# chapter 5: delta-v of the plan for each final time, and the peak thrust acceleration
A_MAX = 5.0                                                      # example engine limit (m/s^2)


def dv_peak(T, N=3000):
    tm, A, dt = plan(R0, V0, T, N)
    c = line_fit(tm, A)
    ts = np.linspace(0, T, 401)
    return np.sum(np.linalg.norm(A, axis=1)) * dt, np.linalg.norm(at(c, ts), axis=0).max()


TS_DV = np.arange(25.0, 130.01, 0.1)
DVP = np.array([dv_peak(T) for T in TS_DV])
DV, PEAK = DVP[:, 0], DVP[:, 1]
I_MIN = int(np.argmin(DV))
T_MIN, DV_MIN, PEAK_MIN = TS_DV[I_MIN], DV[I_MIN], PEAK[I_MIN]
assert 42.5 <= T_MIN <= 43.5 and f"{DV_MIN:.0f}" == "130"         # "near forty three seconds", "about 130 m/s"
assert 5.9 < PEAK_MIN < 6.2                                       # "needs about six"
OK_T = PEAK <= A_MAX
I_OK = int(np.argmin(np.where(OK_T, DV, np.inf)))
T_OK, DV_OK = TS_DV[I_OK], DV[I_OK]
assert np.all(OK_T[I_OK:]) and not np.any(OK_T[:I_OK])          # one boundary: shorter is infeasible
assert 46.5 <= T_OK <= 47.5 and f"{DV_OK:.0f}" == "133"            # "about forty seven seconds", "133 m/s"
assert 2 < DV_OK - DV_MIN < 3                                      # "less than three meters per second more"
SLOPE = (DV[-1] - DV[-101]) / (TS_DV[-1] - TS_DV[-101])
assert abs(SLOPE - 1.62) < 0.01                                    # tail climbs like g t (hover cost)
assert f"{dv_peak(TF)[0]:.0f}" == "136"

# Apollo 11 numbers (Kraft et al. 1970, pp. 2-3)
APOLLO = dict(switch_tgo=60, vert_tgo=10, rod_fps=3, high_gate_ft=7000, low_gate_ft=150)


# ----------------------------------------------------------------------------
# drawing helpers (as in M04)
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


def dashed_path(points, color, sw=5, n=40):
    m = DashedVMobject(polyline(points, color, sw), num_dashes=n)
    m.audit_ok = True
    for x in m.get_family():
        x.audit_ok = True
    return m


def lander(c, tilt_deg=0.0, s=1.0, color=LC):
    """A small lander icon: body, two legs, nozzle; tilted by tilt_deg (thrust direction)."""
    body = Polygon([-0.22, 0.0, 0], [0.22, 0.0, 0], [0.15, 0.3, 0], [-0.15, 0.3, 0],
                   color=color, stroke_width=5, fill_color="#1c3350", fill_opacity=1)
    l1 = Line([-0.2, 0.02, 0], [-0.36, -0.22, 0], color=color, stroke_width=5)
    l2 = Line([0.2, 0.02, 0], [0.36, -0.22, 0], color=color, stroke_width=5)
    nz = Polygon([-0.07, 0.0, 0], [0.07, 0.0, 0], [0.1, -0.12, 0], [-0.1, -0.12, 0], color=color,
                 stroke_width=4, fill_color=color, fill_opacity=0.6)
    g = VGroup(body, l1, l2, nz)
    for m in g:
        m.audit_ok = True
    g.scale(s, about_point=ORIGIN).rotate(-tilt_deg * D2R, about_point=ORIGIN).shift(np.asarray(c, float))
    return g


class World:
    """Maps a plane (downrange x, altitude h, metres) to the screen, one scale for both axes."""

    def __init__(self, origin, s):
        self.o = np.asarray(origin, float)
        self.s = s

    def __call__(self, p):
        return self.o + self.s * np.array([p[0], p[1], 0.0])


class Plot:
    """Axes of a time plot (time to the right); f(t, y) gives a screen point."""

    def __init__(self, x0, x1, y0, y1, t0, t1, v0, v1):
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1
        self.t0, self.t1, self.v0, self.v1 = t0, t1, v0, v1

    def __call__(self, t, v):
        return np.array([self.x0 + (self.x1 - self.x0) * (t - self.t0) / (self.t1 - self.t0),
                         self.y0 + (self.y1 - self.y0) * (v - self.v0) / (self.v1 - self.v0), 0.0])

    def axes(self, zero=True):
        g = VGroup(ok(arrow2([self.x0, self.y0, 0], [self.x1 + 0.35, self.y0, 0], GREY_B, 5, 0.2)),
                   ok(arrow2([self.x0, self.y0, 0], [self.x0, self.y1 + 0.35, 0], GREY_B, 5, 0.2)))
        if zero and self.v0 < 0 < self.v1:
            g.add(dashed(self(self.t0, 0), self(self.t1, 0), GREY_B, 4))
        return g


class Lecture(LectureScene):
    lecture_id = "m09.L2"
    title = "Powered descent: polynomial guidance"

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

    def key_after(self, t, text, cite):
        self.at(t, t.duration - OVL)
        return self.say(text, cite=cite, tone="key")

    def construct(self):
        self.intro()
        self.ch_miss()
        self.ch_energy()
        self.ch_feedback()
        self.ch_apollo()
        self.ch_tgo()
        self.ch_recap()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def ground(self, W, x0, x1, below=None):
        """Flat ground (h = 0) between screen x0 and x1; optionally a shaded band below it."""
        y = W([0, 0])[1]
        g = VGroup(ok(Line([x0, y, 0], [x1, y, 0], color=GROUND, stroke_width=7)))
        if below is not None:
            g.add(ok(Rectangle(width=x1 - x0, height=y - below, stroke_width=0, fill_color=GROUND,
                               fill_opacity=0.25).move_to([(x0 + x1) / 2, (y + below) / 2, 0])))
        return g

    def target_mark(self, p, r=0.16):
        g = VGroup(ok(Circle(radius=r, color=GREEN, stroke_width=5).move_to(p)),
                   Dot(p, radius=0.06, color=GREEN))
        for m in g:
            m.audit_ok = True
        return g

    def accel_plot(self, P, c, T, colors=(AXC, AHC), sw=7):
        return [polyline([P(t, at(c, t)[j]) for t in np.linspace(0, T, 60)], colors[j], sw) for j in range(2)]

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 9 · about 9 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.fitw(card, CX1 - CX0 - 0.6)
        self.mark_small(card[0])

        # Apollo 11 powered descent: three phases (sketch, not to scale; Kraft et al. 1970, p. 2)
        gx0, gx1, gy = -6.2, 6.2, -2.2

        def alt(x):
            return gy + 4.2 * ((x + 5.4) / 11.0) ** 1.8
        gnd = ok(Line([gx0, gy, 0], [gx1, gy, 0], color=GROUND, stroke_width=7))
        pts = [np.array([x, alt(x), 0]) for x in np.linspace(-5.4, 5.6, 80)]
        hg = np.array([-1.4, alt(-1.4), 0])
        lg = np.array([-4.7, alt(-4.7) + 0.12, 0])
        traj = polyline(pts, WHITE, 6)
        pdi = Dot(pts[-1], radius=0.1, color=WHITE)
        d_hg = Dot(hg, radius=0.11, color=YELLOW)
        d_lg = Dot(lg, radius=0.11, color=YELLOW)
        l_br = VGroup(Text("braking", font_size=TX, color=WHITE), Text("for efficiency", font_size=TS, color=GREY_B)
                      ).arrange(DOWN, buff=0.1).move_to([2.3, 1.55, 0])
        l_ap = VGroup(Text("approach", font_size=TX, color=WHITE), Text("crew visibility", font_size=TS, color=GREY_B)
                      ).arrange(DOWN, buff=0.1).move_to([-1.4, 1.25, 0])
        l_la = VGroup(Text("landing", font_size=TX, color=WHITE), Text("manual control", font_size=TS, color=GREY_B)
                      ).arrange(DOWN, buff=0.1).move_to([-4.9, 1.25, 0])
        top = Text("Apollo 11 · powered descent · sketch, not to scale", font_size=TS, color=GREY_B).move_to([0, 2.45, 0])
        self.fitw(top, CX1 - CX0 - 0.3)
        hgl = Text("high gate ≈ 7000 ft", font_size=TS, color=YELLOW).move_to([1.3, -1.85, 0])
        lgl = Text("low gate 150 ft", font_size=TS, color=YELLOW).move_to([-4.6, -1.25, 0])
        for lab in (hgl, lgl, l_br, l_ap, l_la):                 # labels never touch the path
            ys = [alt(x) for x in np.linspace(max(-5.4, lab.get_left()[0]), lab.get_right()[0], 20)]
            assert min(ys) > lab.get_top()[1] + 0.1 or max(ys) < lab.get_bottom()[1] - 0.1
        assert hgl.get_bottom()[1] > gy + 0.1
        quad = Text("braking + approach: quadratic-acceleration guidance", font_size=TS, color=AC).move_to([0, -2.75, 0])
        self.fitw(quad, CX1 - CX0 - 0.3)
        txt = ("Welcome to Module nine, lesson two. Picture the powered descent of Apollo eleven. Its plan had three "
               "phases. First came braking, for efficiency. Then approach, so the crew could see the landing area. Last "
               "came landing, with manual control down to touchdown.")
        with self.S(txt, cite="Kraft et al. 1970, NASA TM X-58038, p. 2") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeOut(card), FadeIn(gnd), FadeIn(top), Create(traj), FadeIn(pdi), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(l_br), run_time=0.8)
            self.at(t, T[4][0])
            self.play(FadeIn(d_hg), FadeIn(l_ap), FadeIn(hgl), run_time=0.8)
            self.at(t, T[5][0])
            self.play(FadeIn(d_lg), FadeIn(l_la), FadeIn(lgl), run_time=0.8)

        txt = ("In the first two phases, one guidance law flew the lander, with new targets for each phase. It shaped "
               "the acceleration as a quadratic in time. Today you build a simpler law of the same family, and you see why it works.")
        with self.S(txt, cite="Kraft et al. 1970, pp. 2–3; Malyuta Survey §3.1, p. 32") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(quad), run_time=1.0)
            self.play(Indicate(traj, color=AC, scale_factor=1.0), run_time=1.5)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("Here is where you are. Lesson one covered guidance on the way up. This lesson brings a lander down. "
               "Lesson three then adds hard limits, with convex optimization.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[1], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[0], color=GREY_B, scale_factor=1.08), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[2], color=YELLOW, scale_factor=1.08), run_time=1.5)

        # recap of M09 L1 -------------------------------------------------------
        h_back = band_title("From lesson 1")
        th = self.l1_thumbs()
        txt = ("Let's look back at lesson one. In a gravity turn, the thrust points along the velocity, and gravity bends "
               "the path. In vacuum, over a flat planet, with the downrange distance free, the best steering angle has a "
               "tangent that changes linearly with time. And the "
               "Shuttle's guidance solved its problem again, about every two seconds.")
        with self.S(txt, cite="Han et al. 2024, §II.A, p. 4, Eq. (1b); Mahajan & Condon 2025, p. 6, Eq. (22); p. 2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Text("1 · compute ZEM, ZEV and the minimum-energy command", font_size=TX),
            Text("2 · explain why feedback repeats the open-loop plan", font_size=TX),
            Text("3 · choose the time-to-go by a delta-v search", font_size=TX),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, compute ZEM and ZEV, and the minimum energy command. Second, "
               "explain why the feedback law repeats the open loop plan. Third, choose the time to go, with a delta v "
               "search under an acceleration limit.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["The miss: ZEM and ZEV", "Minimum energy: a straight line", "Feedback: plan again, every cycle",
                        "Apollo: aim the final acceleration", "Choosing the time-to-go", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l1_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.25)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.3, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.45, 0])
        # 1: gravity turn: thrust along the velocity, the path bends down
        m = mid(0)
        pts = [m + np.array([-1.6 + 3.2 * u, 1.3 - 2.6 * u ** 2 + 0.9 * u, 0]) for u in np.linspace(0, 1, 40)]
        p_ = pts[12]
        d_ = (pts[13] - pts[11]) / np.linalg.norm(pts[13] - pts[11])
        g = VGroup(polyline(pts, GREY_B, 5), Dot(p_, radius=0.1, color=WHITE),
                   ok(arrow2(p_, p_ + 0.9 * d_, AC, 6, 0.2)), ok(arrow2(p_, p_ + 0.8 * DOWN, GC, 6, 0.2)))
        out.append(VGroup(g, cap(0, Text("gravity turn", font_size=TS))))
        # 2: linear tangent law
        m = mid(1)
        out.append(VGroup(MathTex(r"\tan\theta(t)", font_size=MS).move_to(m + 0.45 * UP),
                          MathTex(r"= \tan\theta_0 - c\,t", font_size=MS).move_to(m + 0.35 * DOWN),
                          cap(1, Text("linear tangent", font_size=TS))))
        # 3: re-run every cycle
        m = mid(2)
        circ = ok(Arc(radius=0.85, start_angle=100 * D2R, angle=320 * D2R, arc_center=m, color=AXC, stroke_width=6))
        tipp = m + 0.85 * dirv(60)
        g = VGroup(circ, ok(arrow2(tipp + 0.25 * dirv(-30 + 180), tipp + 0.02 * dirv(-30), AXC, 6, 0.25)),
                   MathTex(r"1.94\ \mathrm{s}", font_size=MS, color=AXC).move_to(m))
        out.append(VGroup(g, cap(2, Text("PEG: solve again", font_size=TS))))
        return out

    # ==================================================================
    # 1 · The miss: ZEM and ZEV
    # ==================================================================
    def ch_miss(self):
        hd = self.heading("1 · The miss: ZEM and ZEV")
        # generic picture first (not to scale)
        gy = -2.0
        gnd0 = ok(Line([CX0 + 0.2, gy, 0], [LBOX[1], gy, 0], color=GROUND, stroke_width=7))
        tgt0 = self.target_mark(np.array([-5.4, gy, 0]))
        lab0 = Text("target", font_size=TS, color=GREEN).move_to([-5.4, gy + 0.55, 0])
        lc = np.array([-2.6, 0.0, 0])
        ldr0 = lander(lc, 0, 1.4)
        gv = ok(arrow2(lc + np.array([0.75, 0.1, 0]), lc + np.array([0.75, -1.1, 0]), GC, 7, 0.24))
        gl = MathTex(r"\mathbf g", font_size=MS, color=GC).next_to(gv, RIGHT, buff=0.15)
        av = ok(arrow2(lc + np.array([0, 0.5, 0]), lc + np.array([0, 1.7, 0]), AC, 7, 0.24))
        al = MathTex(r"\mathbf a", font_size=MS, color=AC).next_to(av, RIGHT, buff=0.15)
        sk0 = Text("sketch", font_size=TS, color=GREY_B).move_to([-5.2, 2.35, 0])
        eom = MathTex(r"\ddot{\mathbf r}", r"=", r"\mathbf a", r"+", r"\mathbf g", font_size=60).move_to([RX, 1.6, 0])
        eom[2].set_color(AC)
        eom[4].set_color(GC)
        ass = VGroup(Text("flat ground, uniform gravity", font_size=TS, color=GREY_B),
                     Text("point mass, no air", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.15).move_to([RX, 0.3, 0])
        txt = ("Here is the setup. A lander flies the last few kilometers above an airless body. The ground is flat, and "
               "gravity is one constant vector. The motion is then simple. The second derivative of r equals a plus g.")
        with self.S(txt, cite="Malyuta Survey §3.1, pp. 30–31, Eq. (59b); Han et al. 2024, p. 4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(gnd0), FadeIn(tgt0), FadeIn(lab0), FadeIn(ldr0), FadeIn(sk0)], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(gv), FadeIn(gl), FadeIn(ass), run_time=1.0)
            self.at(t, T[3][0])
            self.play(GrowArrow(av), FadeIn(al), Write(eom), run_time=1.8)

        dvf = MathTex(r"\Delta v = \int |\mathbf a|\,dt", font_size=MT, color=AC).move_to([RX, -1.0, 0])
        mass = Text("thrust = mass × a", font_size=TS, color=GREY_B).move_to([RX, -2.3, 0])
        txt = ("Here, a means the thrust acceleration. That is the thrust divided by the mass. Gravity is not part of it. "
               "The mass drops out of the problem. The delta v you spend is the integral of the length of a, over time.")
        with self.S(txt, cite="Malyuta Survey p. 31; Vallado §6.7, p. 373, Eq. (6-42)") as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(eom[2], color=AC, scale_factor=1.3), Indicate(av, color=AC, scale_factor=1.1), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(mass), run_time=0.8)
            self.at(t, T[4][0])
            self.play(FadeIn(dvf), run_time=1.0)

        # the example, to scale: x in [-1000, 2000] m, h in [-2525, 1500] m
        s = 5.3 / 4100.0
        W = World([-4.3, 2.25 - s * 1500, 0], s)
        gnd = self.ground(W, CX0 + 0.1, LBOX[1], below=W([0, -2525])[1] - 0.12)
        tgt = self.target_mark(W(RF), 0.11)
        ldr = lander(W(R0) + 0.06 * UP, 0, 0.8)
        lab_t = Text("target", font_size=TS, color=GREEN).move_to(W(RF) + np.array([-0.95, 0.4, 0]))
        q = Text("engine off now: where?", font_size=TX, color=AC)
        self.fitw(q, RW - 0.1)
        q.move_to([RX, 0.1, 0])
        with self.S("Now a simple question. If you switch the engine off now, where are you at the final time?",
                    tone="question") as t:
            self.swap([FadeIn(gnd[0]), FadeIn(tgt), FadeIn(ldr), FadeIn(lab_t), FadeIn(q)], keep=[hd, eom], rt=1.0)
        self.wait(PAUSE)

        coast = dashed_path([W(p) for p in COAST_PTS], GREY_B, 6, 50)
        pc = Dot(W(R_COAST), radius=0.1, color=GREY_B)
        zem_ar = ok(arrow2(W(R_COAST), W(RF) + 0.1 * DL, ZMC, 8, 0.28))
        zl = MathTex(r"\mathbf{ZEM}", font_size=MS, color=ZMC).move_to(
            (W(R_COAST) + W(RF)) / 2 + np.array([-0.8, 0.1, 0]))
        pl = VGroup(Text("coast:", font_size=TS, color=GREY_B), Text("prediction only", font_size=TS, color=GREY_B)
                    ).arrange(DOWN, buff=0.1).move_to([-2.6, -2.2, 0])
        f1 = MathTex(r"\mathbf{ZEM}", r"= \mathbf r_f - \big(\mathbf r + \mathbf v\,t_{go}\;", r"+ \tfrac12\mathbf g\,t_{go}^2",
                     r"\;\big)", font_size=MS)
        f2 = MathTex(r"\mathbf{ZEV}", r"= \mathbf v_f - \big(\mathbf v\;", r"+ \mathbf g\,t_{go}", r"\;\big)", font_size=MS)
        f1[0].set_color(ZMC)
        f2[0].set_color(ZVC)
        fs = VGroup(f1, f2).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        self.fitw(fs, CX1 - LBOX[1] - 0.1)
        fs.move_to([(CX1 + LBOX[1]) / 2, 0.25, 0])
        tg = MathTex(r"t_{go} = t_f - t", font_size=MS, color=GREY_B).move_to([RX, -1.15, 0])
        txt = ("You coast on a ballistic arc, and the arc misses the target. That miss is the zero effort miss, ZEM. "
               "The velocity error at the same moment is the zero effort velocity, ZEV.")
        with self.S(txt, cite="Malyuta Survey §3.1, pp. 31–32, Eqs. (61a)–(61b)") as t:
            T = self.sent_times(t, txt)
            self.swap([Create(coast), FadeIn(gnd[1])], keep=[hd, gnd[0], tgt, ldr, lab_t], rt=1.8)
            self.play(FadeIn(pc), FadeIn(pl), run_time=0.6)
            self.at(t, T[1][0])
            self.play(GrowArrow(zem_ar), FadeIn(zl), FadeIn(f1), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(f2), FadeIn(tg), run_time=1.0)

        ex = VGroup(MathTex(r"\mathbf r = (2000,\ 1500)\ \mathrm{m}", font_size=MS),
                    MathTex(r"\mathbf v = (-60,\ -40)\ \mathrm{m/s}", font_size=MS),
                    MathTex(r"t_{go} = 50\ \mathrm{s}", font_size=MS)).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
        self.fitw(ex, RW - 0.2)
        ex.move_to([RX, 1.95, 0]).shift((min(0.0, CY1 - 0.08 - ex.get_top()[1])) * UP)
        vals = VGroup(MathTex(r"\mathbf{ZEM} =", font_size=MS, color=ZMC),
                      MathTex(rf"({ZEM0[0]:.0f},\ {ZEM0[1]:.0f})\ \mathrm{{m}}", font_size=MS),
                      MathTex(r"\mathbf{ZEV} =", font_size=MS, color=ZVC),
                      MathTex(rf"({ZEV0[0]:.0f},\ {ZEV0[1]:.0f})\ \mathrm{{m/s}}", font_size=MS))
        vals[0:2].arrange(RIGHT, buff=0.2)
        vals[2:4].arrange(RIGHT, buff=0.2)
        VGroup(vals[0:2], vals[2:4]).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(vals, RW - 0.1)
        vals.move_to([RX, -2.25, 0])
        fs2 = fs.copy().move_to([(CX1 + LBOX[1]) / 2, -0.2, 0])
        txt = ("Let's compute it for our example. The lander is two kilometers downrange and one and a half kilometers up. "
               "It moves toward the site at sixty meters per second, and sinks at forty. With fifty seconds to go, the arc "
               "ends one kilometer past the site, and more than two and a half kilometers below it.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ex), fs.animate.move_to([(CX1 + LBOX[1]) / 2, -0.2, 0])],
                      keep=[hd, gnd, tgt, ldr, lab_t, coast, pc, pl, zem_ar, zl, fs], rt=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(vals), Indicate(pc, color=WHITE, scale_factor=1.6), run_time=1.5)
        assert ex.get_bottom()[1] > fs2.get_top()[1] + 0.1 and fs2.get_bottom()[1] > vals.get_top()[1] + 0.1

        qq = Text("a separate gravity term?", font_size=TX, color=AC)
        self.fitw(qq, RW - 0.1)
        qq.move_to([RX, 2.0, 0])
        keep1 = [hd, gnd, tgt, ldr, lab_t, coast, pc, pl, zem_ar, zl, fs, vals]
        with self.S("Time for a quick check. Gravity sits inside ZEM and ZEV. Does the law need a separate gravity term?",
                    tone="question") as t:
            self.swap([FadeIn(qq)], keep=keep1, rt=0.8)
        self.wait(QPAUSE)

        box1 = ok(SurroundingRectangle(f1[2], color=GC, stroke_width=5, buff=0.06))
        box2 = ok(SurroundingRectangle(f2[2], color=GC, stroke_width=5, buff=0.06))
        no = Text("no: gravity is already inside", font_size=TX, color=GC)
        self.fitw(no, RW - 0.1)
        no.move_to([RX, 2.0, 0])
        txt = "No, it does not. ZEM and ZEV already contain the pull of gravity. So a law written in them commands the thrust alone."
        with self.S(txt, cite="Malyuta Survey §3.1, p. 31, Eqs. (60)–(61)") as t:
            self.swap([FadeIn(no), Create(box1), Create(box2)], keep=keep1, rt=1.0)
            self.play(Indicate(VGroup(f1[2], f2[2]), color=GC, scale_factor=1.1), run_time=1.2)
        with self.S("ZEM and ZEV hold everything the guidance must correct, gravity included.",
                    cite="Malyuta Survey §3.1, pp. 31–32", tone="key") as t:
            self.play(Indicate(zem_ar, color=ZMC, scale_factor=1.1), run_time=1.5)

    # ==================================================================
    # 2 · Minimum energy: a straight line
    # ==================================================================
    def ch_energy(self):
        hd = self.heading("2 · Minimum energy: a straight line")
        J = MathTex(r"J = \tfrac12\int_t^{t_f} |\mathbf a|^2\,d\tau", font_size=60, color=AC).move_to([0, 1.7, 0])
        cons = MathTex(r"\mathbf r(t_f) = \mathbf r_f,\quad \mathbf v(t_f) = \mathbf v_f", font_size=MS).move_to([0, 0.4, 0])
        fixed = Text("fixed final time", font_size=TX, color=GREY_B).move_to([0, -0.6, 0])
        txt = ("Now choose the command. You must reach the target position and velocity, exactly at the final time. Of all "
               "the commands that do it, take the one with the smallest integral of a squared. That is a minimum energy "
               "problem, with a fixed final time.")
        with self.S(txt, cite="Malyuta Survey §3.1, p. 31, Problem (59); Everett & Iyer 2020, p. 3, Eq. (5)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(cons)], rt=1.0)
            self.at(t, T[1][0])
            self.play(Write(J), run_time=1.8)
            self.at(t, T[2][0])
            self.play(FadeIn(fixed), run_time=0.8)

        q = Text("the best a(t): what shape?", font_size=TX, color=AC).move_to([0, -1.8, 0])
        with self.S("Before I show it. What shape does the best command have over time?", tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd, J, cons, fixed], rt=0.8)
        self.wait(PAUSE)

        # numerical solution: thrust samples, components over time (no numbers on the a axis)
        P = Plot(0.8, 6.0, -2.5, 1.9, 0, TF, -0.6, 4.0)
        axes = P.axes()
        tl = Text("t", font_size=TS, color=GREY_B).next_to(P(TF, -0.6), RIGHT, buff=0.45)
        t0l = MathTex("0", font_size=MS, color=GREY_B).next_to(P(0, -0.6), DOWN, buff=0.2)
        tfl = MathTex(r"t_f", font_size=MS, color=GREY_B).next_to(P(TF, -0.6), DOWN, buff=0.2)
        al = Text("thrust acceleration", font_size=TS, color=GREY_B).move_to([3.4, 2.45, 0])
        idx = np.linspace(0, len(TM) - 1, 26).astype(int)
        dots = VGroup(*[Dot(P(TM[i], AS[i][j]), radius=0.07, color=(AXC, AHC)[j]) for i in idx for j in range(2)])
        lx, lh = self.accel_plot(P, CL, TF)
        leg = VGroup(Text("up", font_size=TS, color=AHC), Text("downrange", font_size=TS, color=AXC)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([2.2, 1.3, 0])
        ax_l, ah_l = leg[1], leg[0]
        num = VGroup(Text("solved numerically:", font_size=TS, color=GREY_B),
                     Text("2000 free samples", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.12).move_to([LX, 2.0, 0])
        Jk = J.copy().scale(0.8).move_to([LX, 0.6, 0])
        consk = cons.copy().move_to([LX, -0.6, 0])
        self.fitw(consk, LBOX[1] - LBOX[0] - 0.2)
        txt = ("A straight line. Each axis gets an acceleration that changes linearly with time. Let's check it "
               "numerically, without any formula. Every sample is free to move, and still they all line up.")
        with self.S(txt, cite="Malyuta Survey §3.1, p. 32; Everett & Iyer 2020, p. 2, Eq. (1)") as t:
            T = self.sent_times(t, txt)
            self.swap([ReplacementTransform(J, Jk), ReplacementTransform(cons, consk), FadeIn(axes), FadeIn(t0l),
                       FadeIn(tfl), FadeIn(tl), FadeIn(al)], keep=[hd, J, cons], rt=1.2)
            self.play(Create(lx), Create(lh), FadeIn(ax_l), FadeIn(ah_l), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(num), run_time=0.8)
            self.at(t, T[3][0])
            self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.03), run_time=2.0)

        # the cubic path and its four conditions
        s = 4.9 / 2300.0
        W = World([CX0 + 0.75, -2.2, 0], s)
        gnd = self.ground(W, CX0 + 0.1, LBOX[1])
        tgt = self.target_mark(W(RF))
        path = polyline([W(p) for p in PLAN_PTS], LC, 7)
        ldr = lander(W(R0) + 0.05 * UP, 0, 0.8)
        c1 = MathTex(r"\mathbf r,\ \mathbf v", font_size=MS, color=WHITE).move_to(W(R0) + np.array([0.75, -0.55, 0]))
        c2 = MathTex(r"\mathbf r_f,\ \mathbf v_f", font_size=MS, color=GREEN).move_to(W(RF) + np.array([0.1, 1.05, 0]))
        Ph = Plot(-6.2, -4.0, 0.3, 1.75, 0, TF, 0, 1500)
        hcurve = polyline([Ph(t_, h_) for t_, h_ in zip(np.linspace(0, TF, 201), PLAN_PTS[:, 1])], LC, 6)
        hax = Ph.axes(zero=False)
        hlab = Text("h(t)", font_size=TS, color=WHITE).move_to([-4.7, 1.35, 0])
        cub = VGroup(VGroup(Text("altitude: a cubic in t", font_size=TS, color=WHITE), hax, hcurve, hlab),
                     Text("4 coefficients ← 4 conditions", font_size=TS, color=WHITE))
        cub[0][0].move_to([-4.6, 2.45, 0])
        cub[1].move_to([-3.2, -2.75, 0])
        _pp = np.array([W(p_) for p_ in PLAN_PTS])
        _in = _pp[_pp[:, 0] < hax.get_right()[0] + 0.3]
        assert len(_in) == 0 or _in[:, 1].max() < hax.get_bottom()[1] - 0.3          # inset clear of the path
        txt = ("Integrate a straight line twice, and the position is a cubic in time. A cubic has four coefficients. Four "
               "conditions fix them. Position and velocity now, and position and velocity at the end.")
        with self.S(txt, cite="Malyuta Survey §3.1, p. 32 (affine acceleration)", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.swap([FadeIn(gnd), FadeIn(tgt), FadeIn(ldr), Create(path), FadeIn(cub[0])],
                      keep=[hd, axes, t0l, tfl, tl, al, lx, lh, ax_l, ah_l, dots], rt=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(cub[1]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(c1), run_time=0.7)
            self.play(FadeIn(c2), run_time=0.7)

        law = MathTex(r"\mathbf a", r"=", r"k_1", r"\,\frac{\mathbf{ZEM}}{t_{go}^2}", r"+", r"k_2",
                      r"\,\frac{\mathbf{ZEV}}{t_{go}}", font_size=66).move_to([0, 1.0, 0])
        law[0].set_color(AC)
        law[3].set_color(ZMC)
        law[6].set_color(ZVC)
        k1b = ok(SurroundingRectangle(law[2], color=YELLOW, stroke_width=5, buff=0.08))
        k2b = ok(SurroundingRectangle(law[5], color=YELLOW, stroke_width=5, buff=0.08))
        d3 = Text("the two gains k₁, k₂: derivation D3", font_size=TX, color=YELLOW).move_to([0, -0.8, 0])
        txt = ("Now solve for the acceleration right now, and write it with ZEM and ZEV. You get a gain times ZEM over time to "
               "go squared, plus a gain times ZEV over time to go. Finding the two gains is derivation D three.")
        with self.S(txt, cite="Malyuta Survey §3.1, p. 31, Eq. (60) (gains not shown)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(law[0:2])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Write(law[2:]), run_time=2.0)
            self.at(t, T[2][0])
            self.play(Create(k1b), Create(k2b), FadeIn(d3), run_time=1.2)

        e1 = MathTex(r"\text{energy:}\ \int |\mathbf a|^2\,dt", font_size=MS, color=AC)
        e2 = MathTex(r"\text{fuel:}\ \int |\mathbf a|\,dt", font_size=MS, color=GREY_B)
        ee = VGroup(e1, e2).arrange(RIGHT, buff=1.6).move_to([0, -2.2, 0])
        neq = MathTex(r"\neq", font_size=60).move_to([(e1.get_right()[0] + e2.get_left()[0]) / 2, e1.get_center()[1], 0])
        eg = Text("E-guidance (Cherry, 1964)", font_size=TX, color=GREY_B).move_to([0, 2.3, 0])
        txt = ("This law is called E guidance. It minimizes energy, not fuel. Energy adds up the square of the command. "
               "Fuel adds up its length. Lesson three treats minimum fuel.")
        with self.S(txt, cite="Malyuta Survey §3.1, pp. 31–32; Everett & Iyer 2020, p. 3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(eg)], keep=[hd, law, k1b, k2b, d3], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(e1), FadeIn(e2), FadeIn(neq), run_time=1.2)

        # quick check: at rest on the target, no gravity
        s2 = 1.0
        base = np.array([-3.6, -2.3, 0])
        gnd2 = ok(Line(base + 2.2 * LEFT, base + 2.2 * RIGHT, color=GROUND, stroke_width=7))
        tg2 = self.target_mark(base)
        ld2 = lander(base + 0.25 * UP, 0, s2)
        cond = VGroup(Text("at rest on the target", font_size=TS), MathTex(r"\mathbf g = 0", font_size=MS)
                      ).arrange(DOWN, buff=0.2).move_to(base + 1.6 * UP)
        qa = Text("the command?", font_size=TX, color=AC).move_to([2.6, -1.4, 0])
        with self.S("Time for a quick check. You sit at rest on the target, with no gravity. What must the command be?",
                    tone="question") as t:
            self.swap([FadeIn(gnd2), FadeIn(tg2), FadeIn(ld2), FadeIn(cond), FadeIn(qa)], keep=[hd, law, k1b, k2b], rt=1.0)
        self.wait(QPAUSE)

        z = MathTex(r"\mathbf{ZEM} = \mathbf 0,\ \ \mathbf{ZEV} = \mathbf 0", font_size=MS).move_to([2.6, -1.0, 0])
        a0 = MathTex(r"\Rightarrow\ \mathbf a = \mathbf 0", font_size=MT, color=AC).move_to([2.6, -2.1, 0])
        txt = "Zero. ZEM and ZEV are both zero, so the law asks for nothing. Use this case to test your own gains."
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(z)], keep=[hd, law, k1b, k2b, gnd2, tg2, ld2, cond], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(a0), run_time=0.8)
        with self.S("The minimum energy command is a straight line in time, set by ZEM and ZEV.",
                    cite="Malyuta Survey §3.1, pp. 31–32, Eq. (60)", tone="key") as t:
            self.play(Indicate(law, color=AC, scale_factor=1.05), run_time=1.5)

    # ==================================================================
    # 3 · Feedback: plan again, every cycle
    # ==================================================================
    def ch_feedback(self):
        hd = self.heading("3 · Feedback: plan again, every cycle")
        P = Plot(-5.6, 5.4, -2.4, 1.9, 0, TF, -0.6, 4.0)
        axes = P.axes()
        al = Text("thrust acceleration", font_size=TS, color=GREY_B).move_to([-3.4, 2.45, 0])
        lx, lh = self.accel_plot(P, CL, TF, sw=6)
        lx.set_stroke(opacity=0.55)
        lh.set_stroke(opacity=0.55)
        pl = Text("the plan, computed once", font_size=TS, color=GREY_B).move_to([2.3, 2.45, 0])
        loop = Text("explicit guidance: targets considered at every command", font_size=TS, color=AC).move_to([0, -2.85, 0])
        self.fitw(loop, CX1 - CX0 - 0.3)
        txt = ("So far, this is a plan, computed once. Now run the law again at every guidance cycle, from the state you "
               "are in. Explicit guidance works this way. It looks at the targets directly, each time it computes a "
               "command.")
        with self.S(txt, cite="Malyuta Survey §3.1, p. 31") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(axes), FadeIn(al), FadeIn(lx), FadeIn(lh), FadeIn(pl)], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(loop), run_time=1.0)

        q = Text("on the plan: a new command?", font_size=TX, color=AC).move_to([2.3, 2.45, 0])
        with self.S("Before I show it. On the path of the plan, does the new command differ from the plan?",
                    tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd, axes, al, lx, lh, loop], rt=0.8)
        self.wait(PAUSE)

        ks = range(0, NSTEP, 10)
        fd = VGroup(*[Dot(P(k * DT, FB_CMD[k][j]), radius=0.075, color=(AXC, AHC)[j]) for k in ks for j in range(2)])
        same = Text("dots: feedback, once per second", font_size=TS, color=AC).move_to([2.6, 2.45, 0])
        txt = ("Let's fly it. The dots are the feedback commands, once per second. They sit right on the line of the plan. "
               "From a point on the plan, the rest of the flight is the tail of the same problem. Showing it is your "
               "notebook task.")
        with self.S(txt, cite="lesson m09 L2 (objective 2); computed") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(same)], keep=[hd, axes, al, lx, lh, loop], rt=0.8)
            self.play(LaggedStart(*[FadeIn(d) for d in fd], lag_ratio=0.03), run_time=3.0)

        # a 5 m/s velocity error at t = 20 s: open-loop replay vs feedback
        s = 0.0033
        W = World([-6.0, -2.45, 0], s)
        gnd = self.ground(W, CX0 + 0.1, CX1 - 0.1)
        tgt = self.target_mark(W(RF))
        k20 = int(round(T_KICK / DT))
        pre = polyline([W(p) for p in FB_PATH[:k20 + 1]], LC, 6)
        post_ol = dashed_path([W(p) for p in OL_PATH[k20:]], GC, 8, 16)
        post_fb = polyline([W(p) for p in KB_PATH[k20:]], AC, 6)
        kick = Dot(W(FB_PATH[k20]), radius=0.11, color=WHITE)
        kl = Text("t = 20 s: velocity error 5 m/s", font_size=TS, color=WHITE).next_to(W(FB_PATH[k20]), RIGHT, buff=0.35)
        land_ol = Dot(W(OL_R), radius=0.1, color=GC)
        ml = Text(f"old plan: misses by {MISS:.0f} m", font_size=TS, color=GC)
        ml.move_to([W(OL_R)[0] - 0.1 + ml.width / 2, W(OL_R)[1] - 0.4, 0])
        fl = VGroup(Text("feedback:", font_size=TS, color=AC), Text("lands on target", font_size=TS, color=AC)
                    ).arrange(DOWN, buff=0.1)
        fl.move_to([CX0 + 0.1 + fl.width / 2, 1.2, 0])
        fll = dashed(fl.get_bottom() + 0.08 * DOWN + 0.6 * LEFT, W(RF) + 0.22 * UP + 0.05 * LEFT, AC, 4)
        _pp = np.array([W(p_) for p_ in np.vstack([FB_PATH, KB_PATH])])
        _near = _pp[(_pp[:, 1] > fl.get_bottom()[1] - 0.2) & (_pp[:, 1] < fl.get_top()[1] + 0.2)]
        assert ml.get_bottom()[1] > CY0 and (len(_near) == 0 or _near[:, 0].min() > fl.get_right()[0] + 0.3)
        txt = ("Now the real world. At twenty seconds, a velocity error of five meters per second appears. The old plan, "
               "flown blindly, misses by one hundred fifty meters. The feedback law plans again, and lands on the target.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(gnd), FadeIn(tgt), Create(pre)], keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(kick), FadeIn(kl), run_time=0.8)
            self.at(t, T[2][0])
            self.play(Create(post_ol), run_time=1.5)
            self.play(FadeIn(land_ol), FadeIn(ml), run_time=0.6)
            self.at(t, T[3][0])
            self.play(Create(post_fb), run_time=1.5)
            self.play(FadeIn(fl), Create(fll), run_time=0.6)

        # the price: gains like 1/t_go^2; Apollo's end game
        Pg = Plot(-5.6, 0.4, -2.4, 1.8, 50, 0, 0, 1.0)
        gx = VGroup(ok(arrow2(Pg(50, 0), Pg(0, 0) + 0.35 * RIGHT, GREY_B, 5, 0.2)),
                    ok(arrow2(Pg(50, 0), Pg(50, 1.0) + 0.35 * UP, GREY_B, 5, 0.2)))
        tg = np.linspace(50, 6.0, 120)
        yv = (1 / tg ** 2) / (1 / 6.0 ** 2)
        gc = polyline([Pg(a_, b_) for a_, b_ in zip(tg, yv)], AC, 7)
        t50 = MathTex("50", font_size=MS, color=GREY_B).next_to(Pg(50, 0), DOWN, buff=0.2)
        t10 = MathTex("10", font_size=MS, color=GREY_B).next_to(Pg(10, 0), DOWN, buff=0.2)
        tgl = MathTex(r"t_{go}\ (\mathrm{s})", font_size=MS, color=GREY_B).next_to(Pg(0, 0), DOWN, buff=0.2).shift(0.3 * RIGHT)
        gl = MathTex(r"\frac{1}{t_{go}^2}", font_size=MS, color=AC).move_to(Pg(50, 1.0) + np.array([0.9, -0.1, 0]))
        y10 = (1 / 100) / (1 / 36)
        m10 = dashed(Pg(10, 0), Pg(10, y10), GREY_B)
        r25 = MathTex(rf"\times {GAIN_RATIO:.0f}", font_size=MT, color=AC).move_to(Pg(10, y10) + np.array([-1.1, 0.3, 0]))
        ap = VGroup(Text("Apollo, automatic guidance:", font_size=TS, color=WHITE),
                    Text("vertical descent at 10 s to go", font_size=TS, color=WHITE),
                    Text("normally 3 ft/s down", font_size=TS, color=WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        self.fitw(ap, RW - 0.2)
        ap.move_to([RX, 0.2, 0])
        txt = ("There is a price. Look at the ZEM part of the law. It is divided by the square of the time to go. "
               "Compare ten seconds to go with fifty. That factor grows twenty five times. So small errors give large "
               "commands.")
        with self.S(txt, cite="Malyuta Survey §3.1, p. 31, Eq. (60); lesson m09 L2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(gx), FadeIn(t50), FadeIn(t10), FadeIn(tgl)], keep=[hd], rt=1.0)
            self.play(Create(gc), FadeIn(gl), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Create(m10), FadeIn(r25), run_time=1.0)
        txt = ("Apollo, under automatic guidance, did not fly its law to touchdown. At ten seconds to go, a vertical "
               "descent began. Its rate of descent was normally three feet per second.")
        with self.S(txt, cite="Kraft et al. 1970, pp. 2–3") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(ap[0]), run_time=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(ap[1]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(ap[2]), run_time=0.8)

        k1 = Text("on the plan: the same command", font_size=TX, color=AC)
        k2 = Text("off the plan: a new plan from here", font_size=TX, color=AC)
        kk = VGroup(k1, k2).arrange(DOWN, buff=0.4)
        self.fitw(kk, CX1 - CX0 - 0.4)
        kk.move_to([0, 0.3, 0])
        with self.S("On the plan, feedback gives the same command as the plan. Off the plan, it makes a new plan from "
                    "where you are.",
                    cite="Malyuta Survey §3.1, p. 31; lesson m09 L2", tone="key") as t:
            self.swap([FadeIn(k1)], keep=[hd], rt=0.8)
            self.seq(t, [(FadeIn(k2), 0.8)])

    # ==================================================================
    # 4 · Apollo: aim the final acceleration
    # ==================================================================
    def ch_apollo(self):
        hd = self.heading("4 · Apollo: aim the final acceleration")
        base = np.array([-3.4, -1.9, 0])
        gnd = ok(Line([CX0 + 0.2, base[1], 0], [LBOX[1], base[1], 0], color=GROUND, stroke_width=7))
        le = lander(base + np.array([-1.3, 0.75, 0]), TILT_E, 1.6)
        la = lander(base + np.array([1.4, 0.75, 0]), TILT_A, 1.6, APC)
        ae = ok(arrow2(le.get_center() + 0.2 * dirv(90 - TILT_E), le.get_center() + 1.5 * dirv(90 - TILT_E), LC, 6, 0.22))
        aa = ok(arrow2(la.get_center() + 0.2 * UP, la.get_center() + 1.5 * UP, APC, 6, 0.22))
        cle = VGroup(Text("straight line", font_size=TS, color=LC),
                     Text(f"end tilt {TILT_E:.0f}°, free", font_size=TS, color=LC)).arrange(DOWN, buff=0.12)
        cla = VGroup(Text("Apollo-type law", font_size=TS, color=APC),
                     Text("example (thrust):", font_size=TS, color=APC),
                     MathTex(r"\mathbf a_f = -1.2\,\mathbf g", font_size=MS, color=APC)).arrange(DOWN, buff=0.1)
        self.fitw(cle, 3.25)
        self.fitw(cla, 3.1)
        cle.move_to([CX0 + 0.05 + cle.width / 2, base[1] + 3.9, 0])
        cla.move_to([0.25 - cla.width / 2, base[1] + 3.75, 0])
        assert cle.get_right()[0] < cla.get_left()[0] - 0.15
        sk = Text("end of the example flight", font_size=TS, color=GREY_B).move_to([LX, -2.7, 0])
        txt = ("The straight line law has a weakness that mattered to Apollo. You cannot choose the final acceleration. So the final thrust "
               "direction, and with it the lander's attitude, is left free. Apollo's engineers saw that as a setback. "
               "Their crews had to see out.")
        with self.S(txt, cite="Everett & Iyer 2020, p. 3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(gnd), FadeIn(le), FadeIn(cle[0]), FadeIn(sk)], rt=1.0)
            self.at(t, T[2][0])
            self.play(GrowArrow(ae), FadeIn(cle[1]), run_time=1.0)

        # horizontal component of the thrust acceleration: straight line vs quadratic ending at a_f
        P = Plot(0.8, 6.0, -0.75, 1.9, 0, TF, -2.6, 2.6)
        axes = P.axes()
        tfl = MathTex(r"t_f", font_size=MS, color=GREY_B).next_to(P(TF, -2.6), DOWN, buff=0.2)
        lbl = Text("a, downrange part", font_size=TS, color=GREY_B)
        self.fitw(lbl, RW - 0.1)
        lbl.move_to([RX, 2.45, 0])
        e_line = polyline([P(t, at(CL, t)[0]) for t in np.linspace(0, TF, 60)], LC, 7)
        q_line = polyline([P(t, a[0]) for t, a in zip(TQ, AQ)], APC, 7)
        endd = Dot(P(TF, AQ[-1][0]), radius=0.11, color=APC)
        quart = VGroup(Text("acceleration: quadratic", font_size=TS, color=APC),
                       Text("position: quartic", font_size=TS, color=APC),
                       Text("its command: derivation D4", font_size=TS, color=YELLOW)).arrange(DOWN, buff=0.12)
        self.fitw(quart, RW - 0.2)
        quart.move_to([RX, -2.25, 0])
        txt = ("Apollo added one more target, the acceleration at the end. Allow one more coefficient, and the "
               "acceleration becomes a quadratic in time. The position becomes a quartic. The command of this law is "
               "derivation D four. In our example, the final target is a thrust acceleration, pointing straight up. "
               "Gravity stays separate.")
        with self.S(txt, cite="Malyuta Survey §3.1, p. 32, Eq. (62); Everett & Iyer 2020, p. 3, Eqs. (8)–(9)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(axes), FadeIn(tfl), FadeIn(lbl), Create(e_line), run_time=1.2)
            self.play(FadeIn(la), FadeIn(cla), GrowArrow(aa), run_time=1.0)
            self.at(t, T[1][0])
            self.play(Create(q_line), FadeIn(endd), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(quart[0]), FadeIn(quart[1]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(quart[2]), run_time=0.8)
            self.at(t, T[4][0])
            self.play(Indicate(cla[1:], color=APC, scale_factor=1.1), Indicate(aa, color=APC, scale_factor=1.1), run_time=1.5)

        conds = VGroup(MathTex(r"\mathbf r,\ \mathbf v\ \text{now}", font_size=MS),
                       MathTex(r"\mathbf r_f,\ \mathbf v_f,\ \mathbf a_f\ \text{at}\ t_f", font_size=MS, color=APC)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        qn = Text("conditions per axis now?", font_size=TX, color=AC)
        self.fitw(qn, RW - 0.2)
        qn.move_to([RX, 0.9, 0])
        with self.S("Time for a quick check. With the final acceleration added, how many conditions fix each axis?",
                    tone="question") as t:
            self.swap([FadeIn(qn)], keep=[hd, gnd, le, la, ae, aa, cle, cla, sk], rt=0.8)
        self.wait(QPAUSE)

        five = MathTex(r"5\ \text{conditions} = 5\ \text{coefficients}", font_size=MS, color=AC)
        conds.move_to([RX, 0.6, 0])
        five.move_to([RX, -1.0, 0])
        self.fitw(five, RW - 0.2)
        txt = ("Five. Position and velocity now. Position, velocity and acceleration at the end. Five conditions fix the "
               "five coefficients of the position polynomial.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(conds[0])], keep=[hd, gnd, le, la, ae, aa, cle, cla, sk], rt=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(conds[1]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(five), run_time=0.8)

        fact = VGroup(VGroup(Text("braking and approach:", font_size=TS, color=WHITE),
                             Text("same law, own targets", font_size=TS, color=WHITE)).arrange(DOWN, buff=0.12),
                      VGroup(Text("cost: slightly less", font_size=TS, color=GREY_B),
                             Text("payload landed", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.12)
                      ).arrange(DOWN, buff=0.45)
        self.fitw(fact, RW - 0.2)
        fact.move_to([RX, 0.5, 0])
        txt = ("Apollo flew this law in its first two phases, each with its own targets. The price is small. A "
               "NASA study notes that it lands slightly less payload than the straight line law.")
        with self.S(txt, cite="Kraft et al. 1970, pp. 2–3; Everett & Iyer 2020, p. 3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(fact[0])], keep=[hd, gnd, le, la, ae, aa, cle, cla, sk], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(fact[1]), run_time=0.8)
            with self.key_after(t, "If you target the final acceleration, you choose the final attitude.",
                                cite="Everett & Iyer 2020, p. 3") as t2:
                self.seq(t2, [(Indicate(la, color=APC, scale_factor=1.1), 1.5)])

    # ==================================================================
    # 5 · Choosing the time-to-go
    # ==================================================================
    def ch_tgo(self):
        hd = self.heading("5 · Choosing the time-to-go")
        opts = VGroup(Text("two of many ways:", font_size=TX, color=GREY_B),
                      Text("1 · solve a quartic once, then count down", font_size=TX),
                      Text("2 · load a value from pre-flight", font_size=TX),
                      Text("     simulations", font_size=TX)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(opts, CX1 - CX0 - 0.6)
        opts.move_to([0, 0.4, 0])
        opts[3].shift(0.55 * RIGHT)
        txt = ("One number is still open, the final time. There are many ways to set it. One solves a quartic equation in "
               "the time to go once, and then counts it down. Another loads a value found in simulations before flight.")
        with self.S(txt, cite="Everett & Iyer 2020, p. 4, Eq. (11)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(opts[0])], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(opts[1]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeIn(opts[2]), FadeIn(opts[3]), run_time=0.8)

        sh = VGroup(Text("too short", font_size=TX, color=GC),
                    MathTex(r"|\mathbf a| \sim 1/t_{go}^2", font_size=MS, color=GC)).arrange(DOWN, buff=0.25)
        lo = VGroup(Text("too long", font_size=TX, color=AC),
                    MathTex(r"\text{hover: } |\mathbf a| = g,\ \ \Delta v = g\,t", font_size=MS, color=AC)
                    ).arrange(DOWN, buff=0.25)
        self.fitw(lo, RW - 0.2)
        sh.move_to([LX, 0.4, 0])
        lo.move_to([RX, 0.4, 0])
        txt = ("Here, you search it. Look at the trade. Too short, and the command grows like one over time to go squared, "
               "maybe beyond the engine. Too long, and you fight gravity longer. A pure hover needs a thrust acceleration "
               "of g, so it costs g times the hover time.")
        with self.S(txt, cite="lesson m09 L2; Vallado §6.7, p. 373, Eq. (6-42)") as t:
            T = self.sent_times(t, txt)
            self.swap([], keep=[hd], rt=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(sh), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(lo), run_time=1.0)

        q = Text("the cheapest final time?", font_size=TX, color=AC).move_to([0, -1.6, 0])
        with self.S("Before I show it. Is there a cheapest final time, and where?", tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd, sh, lo], rt=0.8)
        self.wait(PAUSE)

        # delta-v of the plan for each final time (computed)
        P = Plot(-5.2, 5.2, -2.3, 1.9, 25, 130, 100, 300)
        axes = P.axes(zero=False)
        ticks = VGroup()
        for tv in (25, 50, 75, 100, 125):
            ticks.add(ok(Line(P(tv, 100) + 0.12 * DOWN, P(tv, 100) + 0.12 * UP, color=GREY_B, stroke_width=4)))
            ticks.add(MathTex(str(tv), font_size=MS, color=GREY_B).next_to(P(tv, 100), DOWN, buff=0.22))
        for dv_ in (150, 250):
            ticks.add(ok(Line(P(25, dv_) + 0.12 * LEFT, P(25, dv_) + 0.12 * RIGHT, color=GREY_B, stroke_width=4)))
            ticks.add(MathTex(str(dv_), font_size=MS, color=GREY_B).next_to(P(25, dv_), LEFT, buff=0.2))
        xl = MathTex(r"t_f\ (\mathrm{s})", font_size=MS, color=GREY_B).next_to(P(130, 100), UP, buff=0.3)
        yl = MathTex(r"\Delta v\ (\mathrm{m/s})", font_size=MS, color=AC).next_to(P(25, 300), RIGHT, buff=0.4)
        sel = TS_DV <= 130
        curve = polyline([P(a_, b_) for a_, b_ in zip(TS_DV[sel][::5], DV[sel][::5])], AC, 7)
        dmin = Dot(P(T_MIN, DV_MIN), radius=0.12, color=WHITE)
        lmin = MathTex(rf"{T_MIN:.0f}\ \mathrm{{s}}:\ {DV_MIN:.0f}\ \mathrm{{m/s}}", font_size=MS).move_to(
            [P(T_MIN, 0)[0] + 0.3, 0.88, 0])
        lml = dashed(P(T_MIN, DV_MIN) + 0.15 * UP, lmin.get_bottom() + 0.08 * DOWN, GREY_B, 4)
        _tl = [t_ for t_ in TS_DV if lmin.get_left()[0] - 0.1 <= P(t_, 0)[0] <= lmin.get_right()[0] + 0.1]
        assert max(P(t_, np.interp(t_, TS_DV, DV))[1] for t_ in _tl) < lmin.get_bottom()[1] - 0.15
        tri0, tri1 = 105.0, 125.0
        d0 = np.interp(tri0, TS_DV, DV)
        tri = VGroup(dashed(P(tri0, d0), P(tri1, d0), GREY_B), dashed(P(tri1, d0), P(tri1, d0 + SLOPE * 20), GREY_B))
        sl = MathTex(rf"+{SLOPE:.2f}\ \text{{per s}}", font_size=MS, color=AC).next_to(P(tri1, d0), DOWN, buff=0.25).shift(
            0.6 * LEFT)
        txt = ("Let's compute the delta v of each plan for our example. The curve has a minimum near forty three seconds, at "
               "about one hundred thirty meters per second. Far to the right, it climbs by one point six two for every "
               "extra second. That is the rate of a hover.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(axes), FadeIn(ticks), FadeIn(xl), FadeIn(yl)], keep=[hd], rt=1.0)
            self.play(Create(curve), run_time=2.0)
            self.at(t, T[1][0])
            self.play(FadeIn(dmin), Create(lml), FadeIn(lmin), run_time=0.8)
            self.at(t, T[2][0])
            self.play(Create(tri), FadeIn(sl), run_time=1.2)

        bad = ok(Rectangle(width=P(T_OK, 100)[0] - P(25, 100)[0], height=P(25, 225)[1] - P(25, 100)[1], stroke_width=0,
                           fill_color=GC, fill_opacity=0.22).move_to((P(25, 100) + P(T_OK, 225)) / 2))
        assert bad.get_top()[1] < lmin.get_bottom()[1] - 0.1 and bad.get_top()[1] < yl.get_bottom()[1] - 0.1
        lim = VGroup(Text("limit 5 m/s² along the whole profile", font_size=TS, color=GC),
                     Text(f"the cheapest plan needs {PEAK_MIN:.1f}", font_size=TS, color=GC)).arrange(DOWN, buff=0.12)
        self.fitw(lim, 7.6)
        lim.move_to([1.9, 1.75, 0])
        dok = Dot(P(T_OK, DV_OK), radius=0.12, color=AC)
        lok = MathTex(rf"{T_OK:.0f}\ \mathrm{{s}}:\ {DV_OK:.0f}\ \mathrm{{m/s}}", font_size=MS, color=AC).next_to(
            P(T_OK, DV_OK), RIGHT, buff=0.3)
        lok.move_to([0.2, 0.55, 0])
        lead = dashed(P(T_OK, DV_OK) + 0.15 * UP, lok.get_bottom() + 0.1 * DOWN + 0.5 * LEFT, AC, 4)
        _tl = [t_ for t_ in TS_DV if lok.get_left()[0] - 0.1 <= P(t_, 0)[0] <= lok.get_right()[0] + 0.1]
        assert max(P(t_, np.interp(t_, TS_DV, DV))[1] for t_ in _tl) < lok.get_bottom()[1] - 0.15
        assert lok.get_top()[1] < 1.4 and lok.get_left()[0] > lmin.get_right()[0] + 0.1 or lok.get_bottom()[1] > lmin.get_top()[1]
        txt = ("Now add an engine limit. Say five meters per second squared, along the whole profile. The cheapest plan "
               "needs about six, so it is not allowed. The best allowed time is about forty seven seconds, for less than "
               "three meters per second more.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(lim[0])], keep=[hd, axes, ticks, xl, yl, curve, dmin, lmin, lml, tri, sl], rt=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(bad), FadeIn(lim[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(dok), Create(lead), FadeIn(lok), run_time=0.8)
            with self.key_after(t, "Search the final time for the least delta v, and check the limit along the whole "
                                   "profile.", cite="lesson m09 L2; Everett & Iyer 2020, p. 4") as t2:
                self.seq(t2, [(Indicate(dok, color=AC, scale_factor=1.6), 1.5)])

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
        # 1: coast arc and ZEM
        c = mid(0)
        s = 2.2 / 4025
        W = World(c + np.array([0.0, -0.04, 0]) - s * np.array([500.0, -512.5, 0]), s)
        g = VGroup(dashed_path([W(p) for p in COAST_PTS], GREY_B, 4, 24), ok(arrow2(W(R_COAST), W(RF), ZMC, 6, 0.18)),
                   Dot(W(R0), radius=0.08, color=WHITE), Dot(W(RF), radius=0.08, color=GREEN))
        out.append(VGroup(g, cap(0, MathTex(r"\mathbf{ZEM},\ \mathbf{ZEV}", font_size=MS))))
        # 2: straight-line command
        c = mid(1)
        P = Plot(c[0] - 1.7, c[0] + 1.7, c[1] - 0.95, c[1] + 0.95, 0, TF, -0.6, 4.0)
        g = VGroup(*self.accel_plot(P, CL, TF, sw=6))
        out.append(VGroup(g, cap(1, Text("a straight line", font_size=TS))))
        # 3: feedback dots on the line
        c = mid(2)
        P = Plot(c[0] - 1.7, c[0] + 1.7, c[1] - 0.95, c[1] + 0.95, 0, TF, -0.6, 4.0)
        g = VGroup(*self.accel_plot(P, CL, TF, sw=4))
        for k in range(0, NSTEP, 50):
            for j in range(2):
                g.add(Dot(P(k * DT, FB_CMD[k][j]), radius=0.06, color=(AXC, AHC)[j]))
        out.append(VGroup(g, cap(2, Text("plan each cycle", font_size=TS))))
        # 4: Apollo: quadratic ending at a_f, upright lander
        c = mid(3)
        P = Plot(c[0] - 1.6, c[0] + 0.6, c[1] - 0.8, c[1] + 0.8, 0, TF, -2.6, 2.6)
        g = VGroup(polyline([P(t, a[0]) for t, a in zip(TQ, AQ)], APC, 6), lander(c + np.array([1.3, -0.2, 0]), 0, 1.0, APC))
        out.append(VGroup(g, cap(3, MathTex(r"\text{target } \mathbf a_f", font_size=MS))))
        # 5: delta-v versus final time
        c = mid(4)
        P = Plot(c[0] - 1.7, c[0] + 1.7, c[1] - 0.95, c[1] + 0.95, 25, 130, 100, 300)
        g = VGroup(polyline([P(a_, b_) for a_, b_ in zip(TS_DV[::10], DV[::10])], AC, 6),
                   Dot(P(T_OK, DV_OK), radius=0.09, color=AC))
        out.append(VGroup(g, cap(4, Text("search the final time", font_size=TS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("ZEM and ZEV are the misses of a coast, with gravity inside. The minimum energy command is a straight line "
               "in time. Flown as feedback, it repeats its plan, and corrects errors as they come. Apollo added a final "
               "acceleration target, for the final attitude. And the final time is a trade. Search it for the least "
               "delta v, within the engine limit.")
        with self.S(txt, cite="Malyuta Survey §3.1, pp. 31–32, Eqs. (60)–(61); Everett & Iyer 2020, pp. 3–4",
                    tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][1], color=ZMC, scale_factor=1.1), run_time=0.9)
            for k in range(1, 5):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=AC),
                     Text("five functions  ·  gnclab check m09.L2", font_size=TX, color=GREY_B),
                     Text("then derive D3 and D4 on paper", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        with self.S("Next, open the lesson notebook. Write the five functions, and run the lesson check. Then fly your law "
                    "with a thrust bias. Before you run it, what do you expect near touchdown? Finally, derive D three and "
                    "D four on paper.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
