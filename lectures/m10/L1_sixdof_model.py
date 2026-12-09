"""m10.L1 - The 6-DOF quadrotor model (animated lecture).

Built on the approved M01 lectures and M04 L1 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M04):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy from the same values the narration uses
  (asserted below): the sideways slide of the tilted drone, the hover thrust of the example
  drone, the torque-free tumble and the RK4 error ratios are real computations;
- all pictures are flat 2-D sketches; exaggerated tilts are captioned as such;
- after every animation a layout check reports content outside the grid, text below the
  phone minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m10.py, lesson m10 L1): the lecture does not show or say the
direction of the rotation from F_B to F_N (the lesson leaves it to the learner and the grader
tests it), no row or column of the mixer B (derivation D1 and drills m10.mixer), no roll or
pitch torque formula, no tilt-acceleration relation (derivation D2, drill m10.hover tilt) and no
answer to the notebook's intermediate-axis prediction (the tumble shown here is a generic one,
not near the intermediate axis). The only rotor torque shown is the sign check for rotor 1
alone, which the lesson states. The code below follows the same rule: the leaning thrust of
the slide example is computed by rotating the thrust vector about the north axis (Rodrigues),
not by any attitude matrix, and the only cross product is rotor 1's sign check.

Course conventions (lesson m10 L1): N = NED (z down, gravity +g e3, altitude h = -z),
B = FRD at the centre of mass, q = q_BN scalar last, A(q) = A_BN passive (M&C product),
omega = rate of B relative to N, in B. Quad X, rotor 1 front right, 2 rear left, 3 front left,
4 rear right, at (+-a, +-a, 0) with a = l / sqrt(2); rotors 1 and 2 counter-clockwise seen from
above, 3 and 4 clockwise. Every cited narration block is listed in L1_sixdof_model.sources.md.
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
NC = GREY_B                       # frame N (world, NED)
XB, YB, ZB = RED, GREEN, "#58c4dd"   # frame B axes (FRD)
TC = YELLOW                       # thrust, highlights
GC = ORANGE                       # gravity
CCW_C = YELLOW                    # rotors 1, 2 (counter-clockwise seen from above)
CW_C = "#58c4dd"                  # rotors 3, 4 (clockwise seen from above)
HC = WHITE                        # conserved quantities
BODY = "#1f4e79"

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
G = 9.81                          # lesson / grader value of g


def lean(v, axis, ang):
    """Rotate the vector v by the angle ang (rad) about the unit axis (Rodrigues, active)."""
    v, k = np.asarray(v, float), np.asarray(axis, float) / np.linalg.norm(axis)
    return v * np.cos(ang) + np.cross(k, v) * np.sin(ang) + k * (k @ v) * (1 - np.cos(ang))


# chapter 2: released at exact hover thrust with 1 deg of roll (right side down), no torque.
# The thrust (along -z_B, i.e. "up" for a level drone) leans with the body: rotate the up
# vector of a level drone about the north axis by the roll angle. A right-side-down roll
# tips the up vector toward east.
ROLL = 1.0
UP_N = np.array([0.0, 0.0, -1.0])                 # NED: up = -z
THR_DIR = lean(UP_N, [1.0, 0, 0], ROLL * D2R)     # right-handed turn about north: right side down
assert THR_DIR[1] > 0 and THR_DIR[2] < 0          # leans toward east, still mostly up


def slide(t_end=3.0, dt=0.001):
    """Translational motion at hover thrust T = m g, attitude held (no torque): RK4 on
    p' = v, v' = g e3 + (T/m) * thrust direction."""
    acc = G * np.array([0, 0, 1.0]) + G * THR_DIR
    y = np.zeros(6)
    out = [y.copy()]
    f = lambda y_: np.r_[y_[3:], acc]
    for _ in range(int(round(t_end / dt))):
        k1 = f(y); k2 = f(y + dt / 2 * k1); k3 = f(y + dt / 2 * k2); k4 = f(y + dt * k3)
        y = y + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        out.append(y.copy())
    return np.array(out)


SL = slide()
SL_T = np.arange(len(SL)) * 0.001
EAST = {k: SL[int(round(k / 0.001)), 1] for k in (0, 1, 2, 3)}
SINK = SL[-1, 2]                                     # z grows = lower
assert f"{EAST[3] * 100:.0f}" == "77" and abs(SL[-1, 0]) < 1e-12       # "about seventy seven centimeters"
assert f"{SINK * 1000:.0f}" == "7" and SINK > 0                         # "seven millimeters lower"
assert EAST[1] < EAST[2] < EAST[3] and EAST[1] > 0

# chapter 4: hover of an example drone (lesson: level, f_i = m g / 4)
M_EX = 0.8
F_HOV = M_EX * G / 4
assert f"{F_HOV:.2f}" == "1.96" and abs(F_HOV - 2) < 0.05                 # "about two newtons"

# chapter 3: sign check for rotor 1 alone (lesson: rolls left, L < 0; nose up, M > 0)
A_ARM = 1.0 / np.sqrt(2)                  # arm 1 (any length: only the signs are used)
R1 = np.array([A_ARM, A_ARM, 0.0])        # front right
TAU1 = np.cross(R1, [0.0, 0.0, -1.0])     # lever torque of a unit thrust along -z_B
assert TAU1[0] < 0 and TAU1[1] > 0 and abs(TAU1[2]) < 1e-15
# equal thrusts: the lever torques of opposite rotors cancel, and so do the yaw reactions
POS = {1: (1, 1), 2: (-1, -1), 3: (1, -1), 4: (-1, 1)}
SPIN = {1: +1, 2: +1, 3: -1, 4: -1}
_tau_eq = sum(np.cross([A_ARM * POS[i][0], A_ARM * POS[i][1], 0], [0, 0, -1.0]) for i in POS)
assert np.allclose(_tau_eq, 0) and sum(SPIN.values()) == 0


# chapter 4: a generic torque-free tumble (equal thrusts), body frame, quaternion scalar last
J_EX = np.diag([4.0, 7.0, 10.0]) * 1e-3          # kg m^2, example inertia
W0 = np.array([3.0, 0.5, 1.5])                     # rad/s, example initial rate (near the minor axis)


def qmul(q, p):
    """M&C product q (x) p, scalar last (M&C Eq. 2.82a)."""
    qv, q4, pv, p4 = q[:3], q[3], p[:3], p[3]
    return np.r_[p4 * qv + q4 * pv - np.cross(qv, pv), q4 * p4 - qv @ pv]


def rot_rhs(x):
    q, w = x[:4], x[4:]
    wd = np.linalg.solve(J_EX, -np.cross(w, J_EX @ w))     # M&C Eq. (3.81), no torque
    qd = 0.5 * qmul(np.r_[w, 0.0], q)                         # M&C Eq. (3.18)
    return np.r_[qd, wd]


def rk4_rot(x, dt):
    k1 = rot_rhs(x); k2 = rot_rhs(x + dt / 2 * k1); k3 = rot_rhs(x + dt / 2 * k2); k4 = rot_rhs(x + dt * k3)
    x = x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    x[:4] /= np.linalg.norm(x[:4])
    return x


def tumble(t_end, dt):
    x = np.r_[0, 0, 0, 1.0, W0]
    out = [x.copy()]
    for _ in range(int(round(t_end / dt))):
        x = rk4_rot(x, dt)
        out.append(x.copy())
    return np.array(out)


TB_DT = 0.004
TB = tumble(4.0, TB_DT)
TB_T = np.arange(len(TB)) * TB_DT
HN = np.linalg.norm(TB[:, 4:] @ J_EX, axis=1)                     # |H_N| = |J omega| (a rotation keeps length)
EROT = 0.5 * np.einsum("ij,jk,ik->i", TB[:, 4:], J_EX, TB[:, 4:])
REL_H = np.ptp(HN) / HN[0]
REL_E = np.ptp(EROT) / EROT[0]
assert REL_H < 1e-8 and REL_E < 1e-8                               # "flat, to many digits"
assert all(np.ptp(TB[:, 4 + k]) > 1.0 for k in range(3))           # every body rate swings
assert np.max(np.abs(np.linalg.norm(TB[:, :4], axis=1) - 1)) < 1e-12
W_MAX = np.max(np.abs(TB[:, 4:]))
assert W_MAX < 4.0
_h2 = np.sum((J_EX @ W0) ** 2); _2t = W0 @ J_EX @ W0
assert _h2 / _2t < J_EX[1, 1] - 0.5e-3       # far from the intermediate-axis separatrix (not the notebook case)

# RK4 convergence on the same tumble: error in omega after 2 s, against a fine reference
T_CONV = 2.0
REF = tumble(T_CONV, 0.0005)[-1, 4:]
STEPS_MS = [16, 8, 4]
ERRS = [np.linalg.norm(tumble(T_CONV, h / 1000)[-1, 4:] - REF) for h in STEPS_MS]
RATIOS = [ERRS[i] / ERRS[i + 1] for i in range(2)]
assert all(14.5 < r < 17.5 for r in RATIOS)                        # "about sixteen times"
RAT_TXT = [f"{r:.1f}" for r in RATIOS]


# ----------------------------------------------------------------------------
# drawing helpers (as in M01-M04)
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


def out_sym(c, r=0.2, color=NC):
    """Vector out of the screen."""
    g = VGroup(Circle(r, color=color, stroke_width=5).move_to(c), Dot(c, radius=0.07, color=color))
    for m in g:
        m.audit_ok = True
    return g


def spin_arrow(c, r, ccw, color, sw=6, start=100):
    """A curved arrow around c: counter-clockwise (ccw=True) or clockwise on screen."""
    ang = 260 * D2R
    a = Arc(radius=r, start_angle=start * D2R, angle=ang if ccw else -ang, arc_center=c,
            color=color, stroke_width=sw)
    a.add_tip(tip_length=0.2, tip_width=0.2)
    a.audit_ok = True
    for x in a.get_family():
        x.audit_ok = True
    return a


GAP_DIR = {1: 225, 2: 45, 3: 315, 4: 135}     # screen direction from each rotor to the hub


def rotor_spin(i, c, r, sw=6):
    """Spin arrow of rotor i around its centre c, with the gap facing the arm."""
    ccw = SPIN[i] > 0
    start = GAP_DIR[i] + 50 if ccw else GAP_DIR[i] - 50
    return spin_arrow(c, r, ccw, CCW_C if ccw else CW_C, sw, start=start)


def quad_side(c, w, tilt_deg=0.0, thrust=0.0, color=WHITE):
    """Side (or rear) view of a quadrotor: a bar with two rotor discs on top; optional thrust
    arrow along the body's up direction. Positive tilt turns the drone clockwise on screen."""
    c = np.asarray(c, float)
    bar = Line(c + w / 2 * LEFT, c + w / 2 * RIGHT, color=color, stroke_width=8)
    hub = Rectangle(width=0.28 * w, height=0.12 * w + 0.06, color=color, stroke_width=4,
                    fill_color=BODY, fill_opacity=1).move_to(c)
    discs = VGroup(*[Ellipse(width=0.42 * w, height=0.09 * w + 0.04, color=GREY_B, stroke_width=4)
                     .move_to(c + s * w / 2 * RIGHT + (0.09 * w + 0.06) * UP) for s in (-1, 1)])
    masts = VGroup(*[Line(c + s * w / 2 * RIGHT, c + s * w / 2 * RIGHT + (0.09 * w + 0.04) * UP,
                          color=color, stroke_width=4) for s in (-1, 1)])
    g = VGroup(bar, masts, discs, hub)
    if thrust > 0:
        g.add(arrow2(c + (0.06 * w + 0.05) * UP, c + (0.06 * w + 0.05 + thrust) * UP, TC, 7, 0.24))
    g.rotate(-tilt_deg * D2R, about_point=c)
    for x in g.get_family():
        x.audit_ok = True
    return g


def quad_top(c, s, numbers=True, color=WHITE):
    """Top view of the quad X (seen from above): x_B forward = screen up, y_B right = screen
    right, z_B down = into the screen. Rotor i at body (+-a, +-a) -> screen (y, x)."""
    c = np.asarray(c, float)
    a = s / np.sqrt(2)
    g = VGroup()
    centers = {}
    for i, (bx, by) in POS.items():
        p = c + np.array([by * a, bx * a, 0])
        centers[i] = p
        g.add(ok(Line(c, p, color=GREY_B, stroke_width=8)))
    rotors = VGroup()
    for i, p in centers.items():
        disc = Circle(radius=0.34 * s, color=CCW_C if SPIN[i] > 0 else CW_C, stroke_width=5,
                      fill_color="#13253d", fill_opacity=1).move_to(p)
        disc.audit_ok = True
        grp = VGroup(disc)
        if numbers:
            grp.add(Text(str(i), font_size=TX, weight="BOLD", color=WHITE).move_to(p))
        rotors.add(grp)
    hub = Square(side_length=0.36 * s, color=color, stroke_width=5, fill_color=BODY, fill_opacity=1).move_to(c)
    hub.audit_ok = True
    g.add(rotors, hub)
    return g, centers, rotors


def plot_axes(x0, x1, y0, y1, color=GREY_B):
    ax = VGroup(ok(arrow2([x0, y0, 0], [x1 + 0.3, y0, 0], color, 5, 0.2)),
                ok(arrow2([x0, y0, 0], [x0, y1 + 0.3, 0], color, 5, 0.2)))
    return ax


class Lecture(LectureScene):
    lecture_id = "m10.L1"
    title = "The 6-DOF quadrotor model"

    # -- checks (as in M01-M04) -------------------------------------------------------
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

    # -- timing helpers (as in M01-M04) -----------------------------------------------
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
        self.ch_frames()
        self.ch_state()
        self.ch_coupling()
        self.ch_mixer()
        self.ch_trust()
        self.ch_recap()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def ned_picture(self, o, drone_h=1.4, label_z=r"z = -1\ \mathrm{m}"):
        """Side view, looking west: north to the right, down = screen down, east out of the
        screen. Ground line through the origin o; a drone above it."""
        o = np.asarray(o, float)
        ground = ok(Line(o + 2.3 * LEFT, o + 2.6 * RIGHT, color=GREY_B, stroke_width=5))
        hatch = VGroup(*[ok(Line(o + x * RIGHT, o + x * RIGHT + 0.25 * np.array([-1, -1, 0]), color=GREY_B,
                                 stroke_width=4)) for x in np.arange(-2.1, 2.6, 0.45)])
        xa = ok(arrow2(o, o + 1.7 * RIGHT, NC, 7))
        za = ok(arrow2(o, o + 1.7 * DOWN, NC, 7))
        xl = Text("x north", font_size=TS, color=NC).next_to(xa.get_end(), DOWN, buff=0.35)
        zl = Text("z down", font_size=TS, color=NC).next_to(za.get_end(), RIGHT, buff=0.2)
        ey = out_sym(o + 0.55 * LEFT + 0.7 * DOWN, 0.2, NC)
        yl = Text("y east", font_size=TS, color=NC).next_to(ey, LEFT, buff=0.15)
        drone = quad_side(o + drone_h * UP, 1.5)
        hl = MathTex(label_z, font_size=MS, color=TC).next_to(drone, RIGHT, buff=0.35)
        return VGroup(ground, hatch), VGroup(xa, za, xl, zl, ey, yl), drone, hl

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 10 · about 9 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.fitw(card, CX1 - CX0 - 0.6)
        self.mark_small(card[0])

        # left: the point mass of Module 9; right: a rigid body with an attitude
        pc = np.array([-3.3, -0.4, 0])
        pad = ok(Line(pc + np.array([-0.9, -1.6, 0]), pc + np.array([0.9, -1.6, 0]), color=GREY_B, stroke_width=6))
        path = ok(CubicBezier(pc + np.array([-2.4, 1.6, 0]), pc + np.array([-1.2, 1.5, 0]),
                              pc + np.array([0.0, 0.0, 0]), pc + np.array([0.0, -1.55, 0]),
                              color=GREY_B, stroke_width=4))
        mp = pc + np.array([-1.05, 0.95, 0])
        mass = Dot(mp, radius=0.16, color=WHITE)
        th = ok(arrow2(mp, mp + np.array([0.45, 0.95, 0]), TC, 7))
        lab_l = Text("Module 9: a point", font_size=TS, color=GREY_B).move_to([pc[0], 2.35, 0])
        bc = np.array([3.3, 0.1, 0])
        body = quad_side(bc, 2.4, tilt_deg=-15, thrust=1.1)
        bx = ok(arrow2(bc, bc + 1.5 * dirv(15), XB, 6))
        bz = ok(arrow2(bc, bc + 1.3 * dirv(-75), ZB, 6))
        rot = ok(Arc(radius=1.55, start_angle=-60 * D2R, angle=50 * D2R, arc_center=bc, color=TC, stroke_width=6))
        rot.add_tip(tip_length=0.2, tip_width=0.2)
        for x in rot.get_family():
            x.audit_ok = True
        lab_r = Text("a real vehicle: it rotates", font_size=TS, color=GREY_B).move_to([bc[0], 2.35, 0])
        camp = VGroup(Text("so: a 6-DOF", font_size=TS, color=TC), Text("simulation campaign", font_size=TS, color=TC)
                     ).arrange(DOWN, buff=0.12).move_to([bc[0], -2.45, 0])
        self.fitw(camp, RW - 0.2)
        flights = Text("Masten test rocket · 7 flights", font_size=TS, color=GREY_B).move_to([pc[0], -2.55, 0])
        self.fitw(flights, LBOX[1] - LBOX[0] - 0.2)

        txt = ("Welcome to Module ten. In Module nine, a convex solver planned a landing for a point mass. "
               "Later, this kind of guidance flew on board a test rocket. The rocket was built by Masten Space Systems. It flew seven test flights.")
        with self.S(txt, cite="Malyuta et al. 2021 (survey, arXiv:2108.02335), p. 34") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeOut(card), FadeIn(pad), FadeIn(lab_l), Create(path), run_time=1.5)
            self.play(FadeIn(mass), GrowArrow(th), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(flights), run_time=1.0)

        txt = ("The same survey names the limit. A three DOF plan cannot include attitude constraints. Only the thrust "
               "direction stands in for the attitude. So an extensive simulation campaign must show that a real six DOF "
               "lander can fly it.")
        with self.S(txt, cite="Malyuta et al. 2021 (survey), p. 34") as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(th, color=TC, scale_factor=1.2), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(body), FadeIn(lab_r), run_time=1.2)
            self.play(GrowArrow(bx), GrowArrow(bz), Create(rot), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(camp), run_time=1.0)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module ten, lesson one. Modules two, seven and nine each used one piece of the vehicle. "
               "Now you build one model with all six degrees of freedom. Lesson two closes the loops around it.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[0], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            for k in (1, 6, 8):
                self.play(Circumscribe(mods[k], color=GREY_B, stroke_width=5, buff=0.08), run_time=0.8)
            self.at(t, T[3][0])
            self.play(Indicate(lessons[1], color=YELLOW, scale_factor=1.08), run_time=1.5)

        # recap of M09 L3 -------------------------------------------------------
        h_back = band_title("From Module 9, lesson 3")
        th2 = self.m09l3_thumbs()
        txt = ("First, a look back. The thrust ring with a hole is not convex. A slack variable lifts it into a convex "
               "set, without loss. And the best thrust runs at maximum, then minimum, then maximum.")
        with self.S(txt, cite="Malyuta et al. 2021 (survey), p. 20, Eqs. (37)–(38); pp. 33–34, Fig. 11") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            self.at(t, max(0.0, T[1][0] - 0.2))
            self.play(FadeIn(th2[0][0]), run_time=1.0)
            self.at(t, max(0.0, T[2][0] - 0.2))
            self.play(FadeIn(th2[0][1]), run_time=1.0)
            self.at(t, max(0.0, T[3][0] - 0.2))
            self.play(FadeIn(th2[1], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Text("1 · write the 13-state model of a quadrotor", font_size=TX),
            Text("2 · build its mixer from the rotor layout", font_size=TX),
            Text("3 · test a simulator with known answers", font_size=TX),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. Write the thirteen state model of a quadrotor. Build its mixer "
               "from the rotor layout. And test a simulator with cases whose answer you know.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["Frames first", "Thirteen numbers", "Tilt to move", "Rotors and the mixer",
                        "Trust your simulator", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def m09l3_thumbs(self):
        """Two pictures of M09 L3: the thrust ring relaxed by a slack (lossless), and the
        max-min-max thrust profile (sketch)."""
        # 1: ring with a hole -> lifted set (sketch)
        c = np.array([-3.3, 0.55, 0])
        ring = VGroup(ok(Annulus(inner_radius=0.7, outer_radius=1.5, color=GREEN, fill_opacity=0.45, stroke_width=0)
                         .move_to(c)),
                      ok(Circle(radius=1.5, color=GREEN, stroke_width=5).move_to(c)),
                      ok(Circle(radius=0.7, color=GREEN, stroke_width=5).move_to(c)))
        ring_l = MathTex(r"\rho_1 \le \|\mathbf T\| \le \rho_2", font_size=MS).move_to(c + 2.1 * DOWN)
        relax = MathTex(r"\|\mathbf T\| \le \Gamma,\ \ \rho_1 \le \Gamma \le \rho_2", font_size=MS, color=TC)
        self.fitw(relax, LBOX[1] - LBOX[0] - 0.2)
        relax.move_to(c + 2.85 * DOWN)
        # 2: max-min-max profile (sketch)
        o = np.array([1.0, -1.2, 0])
        W, H = 4.8, 2.6
        ax = plot_axes(o[0], o[0] + W, o[1], o[1] + H)
        hi, lo = o[1] + 2.2, o[1] + 0.8
        prof = polyline([[o[0], hi, 0], [o[0] + 1.4, hi, 0], [o[0] + 1.4, lo, 0], [o[0] + 3.2, lo, 0],
                         [o[0] + 3.2, hi, 0], [o[0] + W - 0.1, hi, 0]], TC, 7)
        bnds = VGroup(dashed([o[0], hi, 0], [o[0] + W, hi, 0], GREY_B), dashed([o[0], lo, 0], [o[0] + W, lo, 0], GREY_B))
        lr = VGroup(MathTex(r"\rho_2", font_size=MS).next_to([o[0], hi, 0], LEFT, buff=0.15),
                    MathTex(r"\rho_1", font_size=MS).next_to([o[0], lo, 0], LEFT, buff=0.15))
        tl = MathTex(r"t", font_size=MS, color=GREY_B).next_to([o[0] + W + 0.3, o[1], 0], DOWN, buff=0.15)
        cap = Text("max · min · max (sketch)", font_size=TS, color=TC).move_to([o[0] + W / 2, o[1] - 0.75, 0])
        assert cap.get_bottom()[1] > CY0
        return [VGroup(VGroup(ring, ring_l), relax), VGroup(ax, bnds, lr, prof, tl, cap)]

    # ==================================================================
    # 1 · Frames first
    # ==================================================================
    def ch_frames(self):
        hd = self.heading("1 · Frames first")
        conv = VGroup(Text("Check the convention", font_size=TX, color=TC),
                      Text("of every source you use.", font_size=TX, color=TC)).arrange(DOWN, buff=0.2)
        conv.move_to([0, 1.4, 0])
        two = VGroup(MathTex(r"z\ \text{down}", font_size=MT, color=NC), MathTex(r"z\ \text{up}", font_size=MT, color=GREY_B)
                     ).arrange(RIGHT, buff=2.5).move_to([0, -0.6, 0])
        vs = Text("or", font_size=TX, color=GREY_B).move_to(two.get_center())
        txt = ("Every source picks its own axes. Markley and Crassidis warn you to check the conventions of each "
               "source you consult. So write your frames down first.")
        with self.S(txt, cite="M&C §2.9.6, p. 55") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(two), FadeIn(vs)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(conv), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Circumscribe(conv, color=TC, stroke_width=5, buff=0.15), run_time=1.5)

        o = np.array([-3.6, -0.5, 0])
        ground, axes, drone, hl = self.ned_picture(o)
        e1 = MathTex(r"\mathbf g = +g\,\mathbf e_3", font_size=MT, color=GC).move_to([RX + 0.2, 1.6, 0])
        e2 = MathTex(r"h = -z", font_size=MT, color=TC).move_to([RX + 0.2, 0.3, 0])
        e3 = Text("1 m up:  z = −1 m", font_size=TX, color=TC).move_to([RX + 0.2, -0.9, 0])
        gar = ok(arrow2(o + 2.0 * LEFT + 1.9 * UP, o + 2.0 * LEFT + 0.9 * UP, GC, 7))
        gl = MathTex(r"\mathbf g", font_size=MS, color=GC).next_to(gar, RIGHT, buff=0.15)
        txt = ("The world frame N is north, east, down. Its z axis points into the ground. So gravity is plus g "
               "along e three, and altitude is minus z. One meter up means z equals minus one.")
        with self.S(txt, cite="lesson m10 L1, Frames (course convention, NED)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ground), GrowArrow(axes[0]), FadeIn(axes[2])], keep=[hd], rt=1.0)
            self.play(FadeIn(axes[4]), FadeIn(axes[5]), run_time=0.8)
            self.at(t, T[1][0])
            self.play(GrowArrow(axes[1]), FadeIn(axes[3]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(GrowArrow(gar), FadeIn(gl), FadeIn(e1), run_time=1.0)
            self.play(FadeIn(e2), run_time=0.9)
            self.at(t, T[3][0])
            self.play(FadeIn(drone), FadeIn(hl), FadeIn(e3), run_time=1.0)

        # body frame (side view: forward to the right, down = screen down, right wing out of the screen)
        bc = np.array([-3.6, 0.2, 0])
        dr = quad_side(bc, 3.0)
        bxa = ok(arrow2(bc, bc + 2.4 * RIGHT, XB, 7))
        bza = ok(arrow2(bc, bc + 2.0 * DOWN, ZB, 7))
        bya = out_sym(bc + 0.75 * LEFT + 0.7 * DOWN, 0.2, YB)
        bxl = Text("x forward", font_size=TS, color=XB).next_to(bxa.get_end(), DOWN, buff=0.3)
        bzl = Text("z down", font_size=TS, color=ZB).next_to(bza.get_end(), RIGHT, buff=0.2)
        byl = Text("y right", font_size=TS, color=YB).next_to(bya, LEFT, buff=0.15)
        com = Text("origin: centre of mass", font_size=TS, color=GREY_B).move_to([LX, 2.3, 0])
        rpy = VGroup(Text("roll  · about x (forward)", font_size=TX, color=XB),
                     Text("pitch · about y (right)", font_size=TX, color=YB),
                     Text("yaw   · about z (down)", font_size=TX, color=ZB)).arrange(DOWN, aligned_edge=LEFT, buff=0.55)
        self.fitw(rpy, RW - 0.2)
        rpy.move_to([RX + 0.1, 0.1, 0])
        txt = ("The body frame B is forward, right, down, with its origin at the center of mass. Roll turns about the "
               "forward axis, pitch about the right axis, and yaw about the down axis, close to gravity.")
        with self.S(txt, cite="lesson m10 L1, Frames (FRD); M&C §2.9.6, p. 55") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(dr), FadeIn(com)], keep=[hd], rt=1.0)
            self.play(GrowArrow(bxa), FadeIn(bxl), run_time=0.8)
            self.play(FadeIn(bya), FadeIn(byl), run_time=0.8)
            self.play(GrowArrow(bza), FadeIn(bzl), run_time=0.8)
            self.at(t, T[1][0])
            for r in rpy:
                self.play(FadeIn(r, shift=0.2 * RIGHT), run_time=0.9)

        # the trap: a z-up source
        lc, rc = np.array([-3.3, 0.6, 0]), np.array([3.3, 0.6, 0])
        a1 = ok(arrow2(lc + 0.9 * UP, lc + 0.6 * DOWN, NC, 7))
        a2 = ok(arrow2(rc + 0.6 * DOWN, rc + 0.9 * UP, GREY_B, 7))
        l1 = Text("this course: z down", font_size=TX, color=NC).move_to([lc[0], 2.45, 0])
        l2 = Text("2018 Zurich paper: z up", font_size=TX, color=GREY_B).move_to([rc[0], 2.45, 0])
        self.fitw(l2, RW - 0.2)
        q1 = MathTex(r"\dot{\mathbf v} = +g\,\mathbf e_3 + \dots", font_size=MT, color=GC).move_to([lc[0], -1.0, 0])
        q2 = MathTex(r"\dot{\mathbf v} = -g\,\mathbf z_W + \dots", font_size=MT, color=GC).move_to([rc[0], -1.0, 0])
        z1 = MathTex(r"z", font_size=MS, color=NC).next_to(a1.get_end(), RIGHT, buff=0.2)
        z2 = MathTex(r"z_W", font_size=MS, color=GREY_B).next_to(a2.get_end(), RIGHT, buff=0.2)
        flip = Text("same physics, opposite sign", font_size=TX, color=TC).move_to([0, -2.4, 0])
        txt = ("Watch out for this trap. A quadrotor paper from Zurich uses a world z axis that points up. "
               "Its gravity term carries a minus sign. Copy one equation across without converting it, and gravity "
               "points the wrong way.")
        with self.S(txt, cite="Faessler et al. 2018 (arXiv:1712.02402v3), §II and §III, p. 2, Eq. (2)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(l1), GrowArrow(a1), FadeIn(z1), FadeIn(q1)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(l2), GrowArrow(a2), FadeIn(z2), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(q2), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(flip), run_time=0.9)

        # quick check: climb two meters
        o = np.array([-3.6, -0.9, 0])
        ground, axes, drone, _ = self.ned_picture(o, drone_h=0.35)
        z0 = MathTex(r"z = 0", font_size=MS, color=TC).next_to(drone, RIGHT, buff=0.35)
        q = VGroup(Text("climb 2 m:", font_size=TX, color=TC), Text("does z grow or shrink?", font_size=TX, color=TC)
                   ).arrange(DOWN, buff=0.2).move_to([RX + 0.3, 1.5, 0])
        self.fitw(q, RW - 0.2)
        with self.S("Time for a quick check. Your drone climbs two meters. Does z grow or shrink?", tone="question") as t:
            self.swap([FadeIn(ground), FadeIn(axes), FadeIn(drone), FadeIn(z0), FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(QPAUSE)
        z2_ = MathTex(r"z = -2\ \mathrm{m}", font_size=MS, color=TC)
        ans = MathTex(r"0 \;\to\; -2", font_size=MT, color=TC).move_to([RX + 0.3, 0.2, 0])
        with self.S("It shrinks. z goes from zero to minus two.") as t:
            T = self.sent_times(t, "It shrinks. z goes from zero to minus two.")
            self.play(drone.animate.shift(2.0 * UP), z0.animate.shift(2.0 * UP), run_time=1.8)
            z2_.move_to(z0.get_center())
            self.play(ReplacementTransform(z0, z2_), FadeIn(ans), run_time=1.0)
            with self.key_after(t, "In north, east, down, up is minus z.", cite=None) as t2:
                self.seq(t2, [(Circumscribe(z2_, color=TC, stroke_width=5, buff=0.12), 1.5)])

    # ==================================================================
    # 2 · Thirteen numbers
    # ==================================================================
    def ch_state(self):
        hd = self.heading("2 · Thirteen numbers")
        rows = [(r"\mathbf p_N", "3", "position of the centre of mass, in N"),
                (r"\mathbf v_N", "3", "velocity, in N"),
                (r"q_{BN}", "4", "attitude quaternion, scalar last"),
                (r"\boldsymbol\omega_B", "3", "rate of B relative to N, in B")]
        tab = VGroup()
        for i, (sym, n, txt_) in enumerate(rows):
            y = 2.0 - 1.05 * i
            tab.add(VGroup(MathTex(sym, font_size=56).move_to([-5.3, y, 0]),
                           MathTex(n, font_size=56, color=TC).move_to([-3.9, y, 0]),
                           Text(txt_, font_size=TX).move_to([0, y, 0], aligned_edge=LEFT).align_to([-3.1, 0, 0], LEFT)))
        self.fitw(tab, CX1 - CX0 - 0.3)
        tot = MathTex(r"3 + 3 + 4 + 3 = 13", font_size=60, color=TC).move_to([0, -2.4, 0])
        txt = ("The state holds thirteen numbers. Position and velocity of the center of mass, in N. The attitude "
               "quaternion, scalar last. And the body rate omega, the rate of B relative to N, written in B.")
        with self.S(txt, cite="lesson m10 L1, The state; M&C §3.2, p. 71, Eq. (3.18)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(tot)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(tab[0]), run_time=0.8)
            self.play(FadeIn(tab[1]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(tab[2]), run_time=0.9)
            self.at(t, T[3][0])
            self.play(FadeIn(tab[3]), run_time=0.9)

        newton = MathTex(r"\dot{\mathbf p} = \mathbf v,\qquad \dot{\mathbf v} = g\,\mathbf e_3 + \tfrac{1}{m}\,\mathbf F_N",
                         font_size=60).move_to([0, 1.6, 0])
        inert = Text("N treated as inertial", font_size=TX, color=TC).move_to([0, 0.2, 0])
        drop = VGroup(Text("Earth's rotation ignored:", font_size=TX, color=GREY_B),
                      Text("no Coriolis, no centripetal term", font_size=TX, color=GREY_B)).arrange(DOWN, buff=0.2)
        drop.move_to([0, -1.4, 0])
        txt = ("Newton's law holds in an inertial frame. Here you treat N as inertial, and ignore the Earth's rotation. "
               "So the Coriolis and centripetal terms are not in the model.")
        with self.S(txt, cite="M&C §3.3.1, p. 79; §3.1.3, p. 70, Eq. (3.15)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(newton)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(inert), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(drop), run_time=1.0)

        dc = np.array([-3.3, -0.6, 0])
        dr = quad_side(dc, 3.0, thrust=1.9)
        bxa = ok(arrow2(dc, dc + 2.1 * RIGHT, XB, 6))
        bza = ok(arrow2(dc, dc + 1.6 * DOWN, ZB, 6))
        bxl = MathTex(r"\mathbf x_B", font_size=MS, color=XB).next_to(bxa.get_end(), DOWN, buff=0.2)
        bzl = MathTex(r"\mathbf z_B", font_size=MS, color=ZB).next_to(bza.get_end(), RIGHT, buff=0.2)
        tl = MathTex(r"T", font_size=MS, color=TC).move_to(dc + 2.05 * UP + 0.45 * RIGHT)
        fb = MathTex(r"\mathbf F_B = [\,0,\ 0,\ -T\,]^T", font_size=MT, color=TC).move_to([RX + 0.2, 1.5, 0])
        fn = MathTex(r"\mathbf F_N = \ ?", font_size=60, color=TC).move_to([RX + 0.2, 0.0, 0])
        box = ok(SurroundingRectangle(fn, color=TC, buff=0.2, stroke_width=5))
        dec = VGroup(Text("your decision:", font_size=TS, color=GREY_B),
                     Text("the grader tests", font_size=TS, color=GREY_B),
                     Text("the wrong direction", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.15)
        self.fitw(dec, RW - 0.2)
        dec.move_to([RX + 0.2, -1.8, 0])
        txt = ("Each rotor pushes along minus z of the body. So the thrust, in body components, is zero, zero, minus T. "
               "Newton's law needs it in N. Choose the direction of that rotation yourself. The grader has a test for "
               "the wrong one.")
        with self.S(txt, cite="lesson m10 L1, The state and the equations") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(dr), GrowArrow(bxa), FadeIn(bxl), GrowArrow(bza), FadeIn(bzl), FadeIn(tl)], keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(fb), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(fn), Create(box), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(dec), run_time=1.0)

        # rotation in B
        qc = np.array([-3.5, -0.3, 0])
        qt, _, _ = quad_top(qc, 1.5, numbers=False)
        wl = spin_arrow(qc, 1.9, True, TC, 6, start=20)
        wlab = MathTex(r"\boldsymbol\omega", font_size=MS, color=TC).move_to(qc + 2.1 * dirv(10) + 0.35 * UP)
        eu = MathTex(r"J\dot{\boldsymbol\omega} = \boldsymbol\tau - \boldsymbol\omega\times J\boldsymbol\omega",
                     font_size=MT).move_to([RX + 0.2, 1.5, 0])
        qk = MathTex(r"\dot q = \tfrac12\begin{bmatrix}\boldsymbol\omega\\ 0\end{bmatrix}\otimes q",
                     font_size=MT).move_to([RX + 0.2, -0.2, 0])
        inb = Text("in B: J is constant", font_size=TX, color=TC).move_to([RX + 0.2, -2.0, 0])
        txt = ("For the rotation, use the body frame. There, the inertia J is constant, and torques are easier to "
               "write. Euler's equation gives the change of omega. The quaternion follows from omega.")
        with self.S(txt, cite="M&C §3.3.2, p. 84, Eqs. (3.79d), (3.80), (3.81); §3.2.1, p. 71, Eq. (3.18)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(qt)], keep=[hd], rt=1.0)
            self.play(Create(wl), FadeIn(wlab), Rotate(qt, angle=40 * D2R, about_point=qc), run_time=1.6)
            self.at(t, T[1][0])
            self.play(FadeIn(inb), run_time=0.9)
            self.at(t, T[2][0])
            self.play(Write(eu), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Write(qk), run_time=1.5)

        plain = VGroup(Text("translation: in N", font_size=TX, color=NC), Text("rotation: in B", font_size=TX, color=ZB),
                       Text("the quaternion links them", font_size=TX, color=TC)).arrange(DOWN, buff=0.35)
        self.fitw(plain, RW - 0.2)
        plain.move_to([RX + 0.2, 0.2, 0])
        txt = "In plain words, translation lives in N, and rotation lives in B. The attitude quaternion links the two."
        with self.S(txt, tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.swap([FadeIn(plain[0]), FadeIn(plain[1])], keep=[hd, qt, wl, wlab], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(plain[2]), run_time=0.9)

        leave = VGroup(*[Text(s, font_size=TX, color=GREY_B) for s in
                         ("no air drag", "no motor dynamics", "no rotor gyroscopic torques", "no ground effect")]
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.4)
        leave.move_to([LX, 0.3, 0])
        lt = Text("left out of this model", font_size=TX, color=TC).move_to([LX, 2.3, 0])
        real = VGroup(Text("Zurich paper, 2018:", font_size=TS),
                      Text("rotor drag and", font_size=TS),
                      Text("gyroscopic torques", font_size=TS),
                      Text("of the propellers", font_size=TS)).arrange(DOWN, buff=0.2)
        self.fitw(real, RW - 0.2)
        real.move_to([RX, 0.6, 0])
        rq = Text("Eqs. (2) and (4)", font_size=TS, color=GREY_B).next_to(real, DOWN, buff=0.4)
        txt = ("This model leaves out air drag, motor dynamics, rotor gyroscopic torques and ground effect. They are "
               "real. The Zurich paper models rotor drag, and the gyroscopic torques of the propellers.")
        with self.S(txt, cite="lesson m10 L1; Faessler et al. 2018, §III, p. 2, Eqs. (2), (4)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(lt)], keep=[hd], rt=1.0)
            self.play(LaggedStart(*[FadeIn(x, shift=0.2 * RIGHT) for x in leave], lag_ratio=0.5), run_time=2.4)
            self.at(t, T[1][0])
            self.play(FadeIn(real), FadeIn(rq), run_time=1.0)

    # ==================================================================
    # 3 · Tilt to move
    # ==================================================================
    def slide_picture(self):
        """Rear view (looking north): east to the right, down = screen down. The computed
        sideways slide at hover thrust with 1 deg of roll; tilt drawn 12 times larger."""
        y0 = 0.3
        x0, x1 = -5.4, 4.9
        k = (x1 - x0) / EAST[3]
        ghosts = VGroup()
        labs = VGroup()
        for s in (0, 1, 2, 3):
            px = x0 + k * EAST[s]
            g = quad_side([px, y0, 0], 1.0, tilt_deg=12, thrust=0.9 if s in (0, 3) else 0.0)
            if s not in (0, 3):
                g.set_opacity(0.55)
            ghosts.add(g)
            labs.add(MathTex(rf"{s}\ \mathrm{{s}}", font_size=MS, color=GREY_B).move_to([px, y0 - 1.0, 0]))
        floor = dashed([x0 - 0.8, y0 - 0.45, 0], [x1 + 0.8, y0 - 0.45, 0], GREY_B)
        ea = ok(arrow2([x0 - 0.6, -2.35, 0], [x0 + 1.2, -2.35, 0], NC, 6))
        el = Text("east", font_size=TS, color=NC).next_to(ea, RIGHT, buff=0.2)
        meas = VGroup(dashed([x0, y0 + 1.2, 0], [x0, y0 + 1.75, 0], TC), dashed([x1, y0 + 1.2, 0], [x1, y0 + 1.75, 0], TC),
                      ok(DoubleArrow([x0, y0 + 1.5, 0], [x1, y0 + 1.5, 0], buff=0, color=TC, stroke_width=6,
                                     tip_length=0.22)))
        ml = MathTex(rf"{EAST[3] * 100:.0f}\ \mathrm{{cm}}\ \text{{sideways}},\ \ {SINK * 1000:.0f}\ \mathrm{{mm}}\ \text{{lower}}",
                     font_size=MS, color=TC).move_to([0, y0 + 2.15, 0])
        self.fitw(ml, CX1 - CX0 - 0.4)
        note = Text("rear view · tilt drawn 12× larger", font_size=TS, color=GREY_B).move_to([1.6, -2.35, 0])
        return ghosts, labs, floor, VGroup(ea, el), meas, ml, note

    def ch_coupling(self):
        hd = self.heading("3 · Tilt to move")
        ghosts, labs, floor, east, meas, ml, note = self.slide_picture()
        q = Text("hover thrust · 1° roll · released", font_size=TX, color=TC).move_to([0, 2.3, 0])
        with self.S("Before I show it. You release the drone at hover thrust, with one degree of roll. What happens?",
                    tone="question") as t:
            self.swap([FadeIn(hd), FadeIn(ghosts[0]), FadeIn(labs[0]), FadeIn(floor), FadeIn(east), FadeIn(note),
                       FadeIn(q)], rt=1.0)
        self.wait(PAUSE)

        txt = ("Let's compute it. Nothing pulls it back. The thrust leans with the body, so the drone slides sideways. "
               "After three seconds, it is about seventy seven centimeters away, and only seven millimeters lower.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(ghosts[0], color=TC, scale_factor=1.08), run_time=1.0)
            self.at(t, T[2][0])
            for s in (1, 2, 3):
                self.play(FadeIn(ghosts[s]), FadeIn(labs[s]), run_time=0.8)
            self.at(t, T[3][0])
            self.play(FadeOut(q), FadeIn(meas), FadeIn(ml), run_time=1.2)

        # the leaning thrust: its sideways part (sketch)
        g3 = ghosts[3]
        nowing = VGroup(Text("no wing: only thrust and gravity", font_size=TS, color=GREY_B))
        self.fitw(nowing, CX1 - CX0 - 0.4)
        nowing.move_to([0, -1.55, 0])
        txt = ("In plain words, a drone has no wing to push it sideways. Its only forces are the thrust and gravity. So "
               "to push sideways, the thrust must lean, and the whole body leans with it.")
        with self.S(txt, cite="lesson m10 L1, The state and the equations", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(FadeIn(nowing), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Indicate(g3[-1], color=TC, scale_factor=1.15), run_time=1.5)
        with self.S("Translation and rotation are coupled. To move sideways, the drone must tilt first.",
                    cite="lesson m10 L1, Why one more simulator", tone="key") as t:
            self.seq(t, [(Indicate(g3, color=TC, scale_factor=1.1), 1.5), (Circumscribe(ghosts[0], color=TC, stroke_width=5), 1.5)])

    # ==================================================================
    # 4 · Rotors and the mixer
    # ==================================================================
    def ch_mixer(self):
        hd = self.heading("4 · Rotors and the mixer")
        qc = np.array([-3.4, -0.25, 0])
        S_ = 2.3
        qt, cen, rotors = quad_top(qc, S_)
        fwd = ok(arrow2(qc + 0.3 * UP, qc + 1.05 * UP, XB, 7))
        fl = MathTex(r"\mathbf x_B", font_size=MS, color=XB).move_to(qc + 1.0 * UP + 0.42 * RIGHT)
        arm = ok(Line(qc, cen[1], color=TC, stroke_width=8))
        lab_l = MathTex(r"l", font_size=MS, color=TC).move_to((qc + cen[1]) / 2 + 0.3 * np.array([1, -1, 0]))
        tab = VGroup(*[MathTex(s, font_size=MS) for s in (
            r"1\ \text{front right}\ (+a,+a)", r"2\ \text{rear left}\ (-a,-a)",
            r"3\ \text{front left}\ (+a,-a)", r"4\ \text{rear right}\ (-a,+a)")]).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        self.fitw(tab, RW - 0.2)
        tab.move_to([RX + 0.1, 1.0, 0])
        aeq = MathTex(r"a = l/\sqrt{2}", font_size=MT, color=TC).move_to([RX + 0.1, -1.4, 0])
        txt = ("Your vehicle is a quad X. Rotor one is front right, two is rear left, three front left, four rear "
               "right. In body coordinates, each rotor sits at plus or minus the arm length over root two, forward and sideways.")
        with self.S(txt, cite="lesson m10 L1, Rotors and the mixer (course numbering)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(qt), GrowArrow(fwd), FadeIn(fl)], rt=1.0)
            self.at(t, T[1][0])
            for i in range(4):
                self.play(Indicate(rotors[[0, 1, 2, 3][i]], color=WHITE, scale_factor=1.15), FadeIn(tab[i]), run_time=0.75)
            self.at(t, T[2][0])
            self.play(Create(arm), FadeIn(lab_l), FadeIn(aeq), run_time=1.2)

        spins = VGroup(*[rotor_spin(i, cen[i], 0.34 * S_ + 0.22) for i in (1, 2, 3, 4)])
        sp_t = VGroup(Text("1, 2: counter-clockwise", font_size=TX, color=CCW_C),
                      Text("3, 4: clockwise", font_size=TX, color=CW_C),
                      Text("(seen from above)", font_size=TS, color=GREY_B)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(sp_t, RW - 0.2)
        sp_t.move_to([RX + 0.1, 0.9, 0])
        fz = MathTex(r"f_i \ge 0\ \text{along}\ -\mathbf z_B", font_size=MT, color=TC).move_to([RX + 0.1, -1.4, 0])
        self.fitw(fz, RW - 0.2)
        txt = ("Rotors one and two turn counter clockwise, seen from above. Three and four turn clockwise. Each rotor "
               "pushes with a thrust f, along minus z of the body.")
        with self.S(txt, cite="lesson m10 L1, Rotors and the mixer") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(sp_t[0]), FadeIn(sp_t[2])], keep=[hd, qt, fwd, fl], rt=1.0)
            self.play(Create(spins[0]), Create(spins[1]), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(sp_t[1]), Create(spins[2]), Create(spins[3]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(fz), run_time=1.0)

        tq = VGroup(MathTex(r"\boldsymbol\tau_i =", font_size=MT), MathTex(r"\mathbf r_i \times [\,0,\ 0,\ -f_i\,]^T", font_size=MT),
                    MathTex(r"+\ s_i\,c_\tau f_i\,\mathbf e_3", font_size=MT))
        tq[0].move_to([RX - 2.3, 2.0, 0])
        tq[1].next_to(tq[0], RIGHT, buff=0.2)
        tq[2].next_to(tq[1], DOWN, buff=0.75).align_to(tq[1], LEFT)
        self.fitw(tq, RW - 0.1)
        tq[1].set_color(TC)
        tq[2].set_color(CCW_C)
        lev = Text("lever", font_size=TS, color=TC).next_to(tq[1], DOWN, buff=0.12)
        rea = Text("reaction", font_size=TS, color=CCW_C).next_to(tq[2], DOWN, buff=0.12)
        rw = VGroup(Text("internal torque,", font_size=TX, color=GREY_B),
                    Text("as for a reaction wheel", font_size=TX, color=GREY_B)).arrange(DOWN, buff=0.2)
        self.fitw(rw, RW - 0.2)
        rw.move_to([RX + 0.1, -1.2, 0])
        txt = ("Each rotor makes two torques. The first is the lever, the arm crossed with the thrust. The second is a "
               "reaction. The motor drives the propeller against the air. Like a reaction wheel, this is an internal "
               "torque, so the body is pushed the other way.")
        with self.S(txt, cite="lesson m10 L1, Rotors and the mixer; M&C §3.3.5, p. 99") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(tq[0])], keep=[hd, qt, fwd, fl, spins], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(tq[1]), FadeIn(lev), Create(arm), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(tq[2]), FadeIn(rea), run_time=1.2)
            self.at(t, T[4][0])
            self.play(FadeIn(rw), run_time=1.0)

        body_cw = spin_arrow(qc, 0.75, False, WHITE, 7, start=60)
        yaw = VGroup(Text("rotor 1: counter-clockwise", font_size=TX, color=CCW_C),
                     Text("body: clockwise", font_size=TX, color=WHITE),
                     MathTex(r"z\ \text{down:}\ \ N > 0", font_size=MT, color=TC)).arrange(DOWN, buff=0.45)
        self.fitw(yaw, RW - 0.2)
        yaw.move_to([RX + 0.1, 0.4, 0])
        txt = ("Rotor one spins counter clockwise. So the body feels a clockwise torque, seen from above. With z down, "
               "that is a positive yaw torque.")
        with self.S(txt, cite="lesson m10 L1, Rotors and the mixer") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(yaw[0])], keep=[hd, qt, fwd, fl, spins], rt=1.0)
            self.play(Indicate(spins[0], color=CCW_C, scale_factor=1.2), run_time=1.0)
            self.at(t, T[1][0])
            self.play(Create(body_cw), FadeIn(yaw[1]), run_time=1.3)
            self.at(t, T[2][0])
            self.play(FadeIn(yaw[2]), run_time=1.0)

        q = VGroup(Text("only rotor 1 pushes:", font_size=TX, color=TC),
                   Text("which way does it tilt?", font_size=TX, color=TC)).arrange(DOWN, buff=0.2)
        self.fitw(q, RW - 0.1)
        q.move_to([RX + 0.1, 1.6, 0])
        with self.S("Before I show it. Only rotor one pushes. Which way does the drone tilt?", tone="question") as t:
            self.swap([FadeIn(q), Indicate(rotors[0], color=TC, scale_factor=1.2)], keep=[hd, qt, fwd, fl], rt=1.0)
        self.wait(PAUSE)

        up1 = out_sym(cen[1] + 1.05 * UP, 0.22, TC)
        up_l = Text("up", font_size=TS, color=TC).next_to(up1, RIGHT, buff=0.15)
        res = VGroup(MathTex(r"L < 0", font_size=MT, color=XB), Text("rolls left", font_size=TX, color=XB),
                     MathTex(r"M > 0", font_size=MT, color=YB), Text("nose up", font_size=TX, color=YB))
        res[1].next_to(res[0], RIGHT, buff=0.4)
        res[3].next_to(res[2], RIGHT, buff=0.4)
        VGroup(VGroup(res[0], res[1]), VGroup(res[2], res[3])).arrange(DOWN, aligned_edge=LEFT, buff=0.5).move_to([RX + 0.1, -0.6, 0])
        txt = ("Let's take the cross product. The right front corner goes up. So the drone rolls left, a negative L. "
               "And the nose comes up, a positive M.")
        with self.S(txt, cite="lesson m10 L1, Rotors and the mixer (sanity check)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(up1), FadeIn(up_l), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(res[0]), FadeIn(res[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(res[2]), FadeIn(res[3]), run_time=1.0)

        mix = MathTex(r"\begin{bmatrix}T\\ L\\ M\\ N\end{bmatrix} = B\begin{bmatrix}f_1\\ f_2\\ f_3\\ f_4\end{bmatrix}",
                      font_size=56).move_to([-2.6, 0.2, 0])
        bq = MathTex(r"B = \ ?", font_size=MT, color=TC).move_to([2.9, 1.6, 0])
        d1 = VGroup(Text("build it column by column", font_size=TX, color=GREY_B),
                    Text("D1 asks for one row", font_size=TX, color=TC)).arrange(DOWN, buff=0.3).move_to([2.9, 0.1, 0])
        alloc = VGroup(Text("B invertible: allocation", font_size=TX, color=WHITE),
                       Text("(Lesson 2)", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.2).move_to([2.9, -2.0, 0])
        txt = ("Stack the total thrust and the three torques. They are linear in the four rotor thrusts. That gives a "
               "square matrix with four rows, the mixer B. Build it column by column yourself. Derivation D one asks for one row.")
        with self.S(txt, cite="lesson m10 L1, Rotors and the mixer") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(mix)], keep=[hd], rt=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(bq), run_time=0.9)
            self.at(t, T[3][0])
            self.play(FadeIn(d1[0]), run_time=0.9)
            self.at(t, T[4][0])
            self.play(FadeIn(d1[1]), run_time=0.9)
        txt = "B is invertible. So Lesson two can also go backwards, from wanted torques to rotor thrusts. That is the allocation."
        with self.S(txt, cite="lesson m10 L1, Rotors and the mixer") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(alloc), run_time=1.0)
            self.at(t, T[1][0])
            self.play(Indicate(mix, color=TC, scale_factor=1.05), run_time=1.5)

        # quick check: equal thrusts
        qc2 = np.array([-3.4, -0.25, 0])
        qt2, cen2, rot2 = quad_top(qc2, S_)
        sp2 = VGroup(*[rotor_spin(i, cen2[i], 0.34 * S_ + 0.22) for i in (1, 2, 3, 4)])
        eqf = MathTex(r"f_1 = f_2 = f_3 = f_4", font_size=MT, color=TC).move_to([RX + 0.1, 1.6, 0])
        with self.S("Time for a quick check. All four rotors push equally. What torque do they make?", tone="question") as t:
            self.swap([FadeIn(qt2), FadeIn(sp2), FadeIn(eqf)], keep=[hd], rt=1.0)
        self.wait(QPAUSE)
        def _seg(a, b):
            u = (b - a) / np.linalg.norm(b - a)
            return VGroup(dashed(a + 0.45 * S_ * u, qc2 - 0.3 * S_ * u, TC, 5), dashed(qc2 + 0.3 * S_ * u, b - 0.45 * S_ * u, TC, 5))
        pairs = VGroup(_seg(cen2[1], cen2[2]), _seg(cen2[3], cen2[4]))
        z = MathTex(r"\boldsymbol\tau = \mathbf 0", font_size=60, color=TC).move_to([RX + 0.1, 0.1, 0])
        why = VGroup(Text("levers: opposites cancel", font_size=TS),
                     Text("spins: 1, 2 against 3, 4", font_size=TS)).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        self.fitw(why, RW - 0.2)
        why.move_to([RX + 0.1, -1.6, 0])
        txt = "Zero. The lever torques of opposite rotors cancel, and the two spin directions cancel too."
        with self.S(txt, cite="lesson m10 L1, How to trust a simulator") as t:
            T = self.sent_times(t, txt)
            self.play(Create(pairs), FadeIn(z), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(why), run_time=1.0)
            with self.key_after(t, "Equal thrusts give pure thrust, and no torque.", cite=None) as t2:
                self.seq(t2, [(Circumscribe(z, color=TC, stroke_width=5, buff=0.15), 1.5)])

    # ==================================================================
    # 5 · Trust your simulator
    # ==================================================================
    def ch_trust(self):
        hd = self.heading("5 · Trust your simulator")
        boxes = VGroup()
        for i, s in enumerate(("compare with analysis", "refinement studies", "other recognized tools")):
            r = RoundedRectangle(width=5.6, height=0.95, corner_radius=0.12, color=TC, stroke_width=5)
            r.audit_ok = True
            boxes.add(VGroup(r, Text(s, font_size=TX)).move_to([1.9, 1.3 - 1.3 * i, 0]))
        lad = VGroup(Text("NASA LADEE", font_size=TX, color=TC), Text("spacecraft", font_size=TX, color=GREY_B),
                     Text("simulation", font_size=TX, color=GREY_B)).arrange(DOWN, buff=0.2).move_to([-4.6, 0.0, 0])
        arrows = VGroup(*[ok(arrow2([-3.2, 0.0, 0], b.get_left() + 0.1 * LEFT, GREY_B, 5, 0.2)) for b in boxes])
        nod = Text("no flight data yet: use exact answers", font_size=TX, color=TC).move_to([0, -2.5, 0])
        txt = ("There is no flight data yet. But physics gives exact answers in special cases. NASA's Ladee "
               "mission checked its spacecraft simulation in a similar way. Depending on the model, they compared it with "
               "analysis, ran refinement studies, or used other recognized tools.")
        with self.S(txt, cite="Gundy-Burlet 2013 (NTRS 20130011682), §II, pp. 2–3; §VI, p. 5") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(nod)], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(lad), run_time=1.0)
            self.at(t, T[3][0])
            for k in range(3):
                self.play(GrowArrow(arrows[k]), FadeIn(boxes[k]), run_time=0.8)

        # tests 1 and 2
        hc = np.array([-3.3, 0.2, 0])
        hov = quad_side(hc, 3.0)
        fa = VGroup(*[ok(arrow2(hc + x * RIGHT + 0.35 * UP, hc + x * RIGHT + 1.15 * UP, TC, 6, 0.2)) for x in (-1.2, 1.2)])
        t1 = Text("1 · equilibrium", font_size=TX, color=TC).move_to([LX, 2.3, 0])
        h1 = MathTex(r"f_i = \tfrac{mg}{4}", font_size=MT).move_to([LX, -1.0, 0])
        h2 = MathTex(rf"m = {M_EX}\ \mathrm{{kg}}:\ \ f_i \approx {F_HOV:.2f}\ \mathrm{{N}}", font_size=MS, color=TC)
        self.fitw(h2, LBOX[1] - LBOX[0] - 0.2)
        h2.move_to([LX, -2.1, 0])
        fc = np.array([3.3, 0.6, 0])
        ff = quad_side(fc, 2.6, tilt_deg=30)
        ga = ok(arrow2(fc + 0.3 * DOWN, fc + 1.6 * DOWN, GC, 7))
        t2 = Text("2 · free fall", font_size=TX, color=TC).move_to([RX, 2.3, 0])
        f1 = MathTex(r"\dot{\mathbf v} = g\,\mathbf e_3", font_size=MT, color=GC).move_to([RX, -1.6, 0])
        f2 = Text("rotors off, any attitude", font_size=TS, color=GREY_B).move_to([RX, -2.5, 0])
        txt = ("Test one is equilibrium. Level, with every rotor at m g over four, every derivative is zero, at any "
               "yaw. For a zero point eight kilogram drone, that is about two newtons per rotor.")
        with self.S(txt, cite="lesson m10 L1, How to trust a simulator (test 1)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(t1), FadeIn(hov)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(fa), FadeIn(h1), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(h2), run_time=1.0)
        txt = "Test two is free fall. With the rotors off, the acceleration is g, straight down, at every attitude."
        with self.S(txt, cite="lesson m10 L1, How to trust a simulator (test 2)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(t2), FadeIn(ff), run_time=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(ga), FadeIn(f1), FadeIn(f2), run_time=1.0)
            self.play(Rotate(ff, angle=-60 * D2R, about_point=fc), run_time=1.5)

        # total energy with rotors off, and the sign question
        en = MathTex(r"E = \tfrac12 m\|\mathbf v\|^2 + \tfrac12\boldsymbol\omega^T J\boldsymbol\omega", r"\ -\ m g z",
                     font_size=MT)
        self.fitw(en, CX1 - CX0 - 0.4)
        en.move_to([0, 1.0, 0])
        en_t = Text("rotors off: constant", font_size=TX, color=GREY_B).move_to([0, 2.3, 0])
        txt = ("With the rotors off, the total energy stays constant too. It is the kinetic energy of both motions, "
               "minus m g z.")
        with self.S(txt, cite="lesson m10 L1, How to trust a simulator (3)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(en_t), FadeIn(en[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(en[1]), run_time=1.0)
        with self.S("Time for a quick check. Why does m g z carry a minus sign?", tone="question") as t:
            self.play(Circumscribe(en[1], color=TC, stroke_width=5, buff=0.12), run_time=1.5)
        self.wait(QPAUSE)
        o = np.array([-1.2, -0.9, 0])
        za = ok(arrow2(o, o + 1.6 * DOWN, NC, 7))
        zl = MathTex(r"z", font_size=MS, color=NC).next_to(za.get_end(), RIGHT, buff=0.2)
        fall = quad_side(o + 1.4 * RIGHT + 0.2 * DOWN, 1.2)
        fl_ = ok(arrow2(o + 1.4 * RIGHT + 0.6 * DOWN, o + 1.4 * RIGHT + 1.9 * DOWN, GC, 7))
        lab = Text("falls: z grows, m g z grows", font_size=TS, color=GC).move_to([3.4, -1.6, 0])
        self.fitw(lab, RW - 0.4)
        txt = "Because z points down. As the drone falls, z grows. So the stored energy, minus m g z, drops."
        with self.S(txt, cite="lesson m10 L1, Frames and How to trust a simulator (3)") as t:
            T = self.sent_times(t, txt)
            self.play(GrowArrow(za), FadeIn(zl), FadeIn(fall), run_time=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(fl_), FadeIn(lab), run_time=1.0)
            with self.key_after(t, "In north, east, down, falling means z grows.", cite=None) as t2:
                self.seq(t2, [(Indicate(en[1], color=TC, scale_factor=1.1), 1.5)])

        # test 3: conservation, computed tumble
        x0, x1 = -5.2, 5.6
        yw0, yw1 = -0.2, 2.1
        yh = -1.9
        span = x1 - x0
        sc = (yw1 - yw0) / (2 * 4.0)

        def P(tt, v, ymid):
            return np.array([x0 + span * tt / TB_T[-1], ymid + sc * v, 0])
        ymid = (yw0 + yw1) / 2
        axw = plot_axes(x0, x1, yw0, yw1)
        zero = dashed([x0, ymid, 0], [x1, ymid, 0], GREY_B, 4)
        idx = np.arange(0, len(TB), 4)
        curves = VGroup(*[polyline([P(TB_T[i], TB[i, 4 + k], ymid) for i in idx], c, 6)
                          for k, c in enumerate((XB, YB, ZB))])
        wl = MathTex(r"\boldsymbol\omega_B", font_size=MS, color=WHITE).move_to([x0 - 0.55, yw1 - 0.1, 0])
        axh = plot_axes(x0, x1, yh - 0.9, yh + 0.6)
        # relative change drawn to scale: 0.5 scene units = 10 % (the computed change is < 1e-8)
        hline = polyline([[x0 + span * TB_T[i] / TB_T[-1], yh + 0.2 + 5.0 * (HN[i] / HN[0] - 1), 0] for i in idx], HC, 7)
        eline = polyline([[x0 + span * TB_T[i] / TB_T[-1], yh - 0.6 + 5.0 * (EROT[i] / EROT[0] - 1), 0] for i in idx], TC, 7)
        hl = MathTex(r"|\mathbf H_N|", font_size=MS, color=HC).move_to([x1 - 0.6, yh + 0.6, 0])
        elab = MathTex(r"E_{rot}", font_size=MS, color=TC).move_to([x1 - 0.6, yh - 0.2, 0])
        rel = Text(f"relative change < 1e-8", font_size=TS, color=GREY_B).move_to([-1.6, yh + 0.65, 0])
        t3 = Text("3 · conservation", font_size=TX, color=TC).move_to([0, 2.55, 0])
        txt = ("Test three is conservation. With equal thrusts, there is no torque. Then the angular momentum, seen "
               "in N, stays constant, and so does the rotational energy. Even while the body tumbles.")
        with self.S(txt, cite="M&C §3.3.1, p. 79, Eq. (3.58); §3.3.2, p. 83, Eq. (3.77); §3.3.3.1, p. 84") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(t3)], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(axh), Create(hline), FadeIn(hl), run_time=1.2)
            self.play(Create(eline), FadeIn(elab), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(axw), FadeIn(zero), FadeIn(wl), run_time=0.8)
        txt = ("Let's simulate a tumble. The three body rates swing back and forth. But the angular momentum and the "
               "energy stay flat, to many digits.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(*[Create(c) for c in curves], run_time=min(3.5, max(1.5, T[1][1] - 0.3)), rate_func=linear)
            self.at(t, T[2][0])
            self.play(FadeIn(rel), Indicate(hline, color=HC, scale_factor=1.03), run_time=1.2)

        # integration (lesson "Integration")
        integ = VGroup(Text("one RK4 step of length Δt", font_size=TX),
                       Text("rotor thrusts held over the step", font_size=TX),
                       Text("then normalize q", font_size=TX, color=TC),
                       Text("grader: a 4 ms step is accurate enough", font_size=TX, color=GREY_B)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        self.fitw(integ, CX1 - CX0 - 0.6)
        integ.move_to(center_of(CBOX))
        txt = ("Your step function uses RK4, with each rotor's thrust held constant over the step. After each step, "
               "normalize q. The lesson check makes sure that a four millisecond step is accurate enough.")
        with self.S(txt, cite="lesson m10 L1, Integration") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(integ[0]), FadeIn(integ[1])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(integ[2]), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(integ[3]), run_time=0.9)

        # test 4: convergence order
        q = Text("halve the RK4 step: error smaller by?", font_size=TX, color=TC).move_to([0, 2.3, 0])
        self.fitw(q, CX1 - CX0 - 0.4)
        t4 = Text("4 · convergence order", font_size=TX, color=TC).move_to([0, 2.3, 0])
        with self.S("Before I show it. You cut the RK4 step in half. How much smaller is the error?", tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(PAUSE)
        lg = np.log10(ERRS)
        lo_ = np.floor(lg.min()) - 0.5
        bx0, bw, gap = -4.6, 1.6, 1.5
        ybase, yscale = -2.2, 3.4 / (lg.max() - lo_)
        bars, blabs, rlabs = VGroup(), VGroup(), VGroup()
        for i, (h, e) in enumerate(zip(STEPS_MS, ERRS)):
            xm = bx0 + i * (bw + gap)
            ht = (np.log10(e) - lo_) * yscale
            r = Rectangle(width=bw, height=ht, color=TC, fill_color=TC, fill_opacity=0.5, stroke_width=4)
            r.move_to([xm, ybase + ht / 2, 0])
            r.audit_ok = True
            bars.add(r)
            blabs.add(MathTex(rf"{h}\ \mathrm{{ms}}", font_size=MS).move_to([xm, ybase - 0.45, 0]))
            if i:
                rlabs.add(MathTex(rf"\div {RAT_TXT[i - 1]}", font_size=MT, color=TC)
                          .move_to([xm - (bw + gap) / 2, ybase + ht + 0.75, 0]))
        logn = VGroup(Text("error in ω after 2 s", font_size=TS, color=GREY_B),
                      Text("(log scale)", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.12)
        logn.move_to([CX1 - logn.width / 2 - 0.1, 1.4, 0])
        txt = ("RK4 has a fourth order global error. So each halving should cut the error about sixteen times. "
               "Let's check it on the tumble. Here are the ratios.")
        with self.S(txt, cite="Vallado §8.5, p. 529") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(t4), FadeIn(blabs), FadeIn(logn)], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.4), run_time=1.8)
            self.at(t, T[3][0])
            self.play(FadeIn(rlabs), run_time=1.0)

        # test 5 and the definitions
        five = Text("5 · an independent model (rotation matrix, other integrator)", font_size=TX, color=TC)
        self.fitw(five, CX1 - CX0 - 0.3)
        five.move_to([0, 2.3, 0])
        ver = VGroup(Text("verification", font_size=40, weight="BOLD", color=TC),
                     Text("code ↔ equations", font_size=TX)).arrange(DOWN, buff=0.3).move_to([-3.3, 0.2, 0])
        val = VGroup(Text("validation", font_size=40, weight="BOLD", color=GREY_B),
                     Text("model ↔ reality", font_size=TX)).arrange(DOWN, buff=0.3).move_to([3.3, 0.2, 0])
        need = Text("needs real flight data", font_size=TS, color=GREY_B).move_to([3.3, -1.3, 0])
        self.fitw(need, RW - 0.2)
        txt = ("Test five is an independent model, for example a rotation matrix instead of the quaternion. All five "
               "tests are verification. They show how well the code solves its equations. Validation asks how well "
               "the model reflects reality. That needs data from the real vehicle.")
        with self.S(txt, cite="lesson m10 L1 (test 5); Gundy-Burlet 2013, §III, p. 3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(five)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(ver), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(val), run_time=1.0)
            self.at(t, T[4][0])
            self.play(FadeIn(need), run_time=0.9)
            with self.key_after(t, "Verify first, with exact answers. Validate later, with the real drone.", cite=None) as t2:
                self.seq(t2, [(Circumscribe(ver, color=TC, stroke_width=5, buff=0.15), 1.5)])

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
        # 1: NED, up = -z
        c = mid(0)
        o = c + np.array([-0.6, 0.15, 0])
        g = VGroup(ok(Line(o + 1.0 * LEFT, o + 1.9 * RIGHT, color=GREY_B, stroke_width=5)),
                   ok(arrow2(o, o + 1.2 * RIGHT, NC, 6, 0.2)), ok(arrow2(o, o + 1.0 * DOWN, NC, 6, 0.2)),
                   ok(arrow2(o + 1.6 * RIGHT + 0.05 * UP, o + 1.6 * RIGHT + 0.65 * UP, TC, 6, 0.2)))
        out.append(VGroup(g, cap(0, MathTex(r"\text{up} = -z", font_size=MS, color=TC))))
        # 2: 13 numbers
        c = mid(1)
        g = VGroup(MathTex(r"\mathbf p_N\ \mathbf v_N\ q_{BN}\ \boldsymbol\omega_B", font_size=MS))
        self.fitw(g, cw - 0.3)
        g.move_to(c)
        out.append(VGroup(g, cap(1, MathTex(r"3+3+4+3 = 13", font_size=MS, color=TC))))
        # 3: tilt to move
        c = mid(2)
        d = quad_side(c + 0.25 * LEFT, 1.3, tilt_deg=15, thrust=0.8)
        g = VGroup(d, ok(arrow2(c + 0.6 * RIGHT + 0.2 * DOWN, c + 1.6 * RIGHT + 0.2 * DOWN, TC, 6, 0.2)))
        out.append(VGroup(g, cap(2, Text("tilt to move", font_size=TS, color=TC))))
        # 4: mixer top view
        c = mid(3)
        qt, cen, _ = quad_top(c, 0.95, numbers=False)
        sp = VGroup(*[rotor_spin(i, cen[i], 0.34 * 0.95 + 0.12, 5) for i in (1, 2, 3, 4)])
        out.append(VGroup(VGroup(qt, sp), cap(3, Text("mixer B", font_size=TS))))
        # 5: convergence bars
        c = mid(4)
        g = VGroup()
        for i, hgt in enumerate((1.2, 0.8, 0.4)):
            r = Rectangle(width=0.55, height=hgt, color=TC, fill_color=TC, fill_opacity=0.5, stroke_width=4)
            r.move_to(c + np.array([-0.9 + 0.9 * i, -0.6 + hgt / 2, 0]))
            r.audit_ok = True
            g.add(r)
        out.append(VGroup(g, cap(4, Text("exact answers verify", font_size=TS, color=TC))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("Write the frames down first. In north, east, down, up is minus z. The state has thirteen numbers. "
               "And to move, the drone must tilt.")
        with self.S(txt, cite="lesson m10 L1; M&C §2.9.6, p. 55", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][1], color=TC, scale_factor=1.1), run_time=0.9)
            for k in range(1, 3):
                self.at(t, max(0.0, T[k + 1][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)
        txt = ("Each rotor adds a lever torque and a reaction torque. The mixer stacks them. And cases with exact "
               "answers verify your simulator.")
        with self.S(txt, cite="lesson m10 L1; M&C §3.3.5, p. 99; Vallado §8.5, p. 529", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(FadeIn(th[3], scale=0.9), run_time=0.9)
            self.at(t, max(0.0, T[2][0] - 0.3))
            self.play(FadeIn(th[4], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=TC),
                     Text("five functions  ·  gnclab check m10.L1", font_size=TX, color=GREY_B),
                     Text("D1, D2 on paper  ·  gnclab drill m10.L1", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        self.fitw(nxt[2], CX1 - CX0 - 0.3)
        with self.S("Next, open the lesson notebook. Write the five functions, and run the lesson check. Then derive "
                    "D one and D two on paper, and run the drill.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
