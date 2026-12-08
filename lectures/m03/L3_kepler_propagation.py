"""m03.L3 - Kepler's equation and propagation (animated lecture).

Built on the approved M01 lectures and the M02/M03 lectures (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01 and M02):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy/scipy from the same values the
  narration uses (asserted below);
- after every animation a layout check reports content outside the grid,
  text below the phone minimum sizes and lines thinner than 4.

Examiner rule: this lecture does not show or say the half-angle relation between E and nu
(derivation D5), the written-out Newton update for Kepler's equation (derivation D6), f in
terms of a, r0 and dE (derivation D7), a safe start value for Newton (the lesson's design
task), the sine/cosine conversion formulas between the anomalies (graded functions), or the
notebook's error plot against solve_ivp (the learner predicts it). It does not answer the
lesson's check-yourself questions. The scene code below does not contain a Kepler solver or
a propagator either: E is found with a bracketed root finder (scipy brentq) on the equation
shown on screen, the Newton picture uses the generic tangent step of Vallado Eq. (2-51), and
f and g come from their cross-product definitions (Vallado Eqs. 2-59 to 2-62).

Course conventions (lesson m03 L3, Vallado §2.2-2.3): M = n (t - t_p), n = sqrt(mu/a^3),
M = E - e sin E, x = a(cos E - e), y = a sqrt(1 - e^2) sin E, r = a(1 - e cos E) in the
perifocal frame (focus at the origin, periapsis on +x); hyperbola: a < 0, M = e sinh H - H,
r = a(1 - e cosh H); r = f r0 + g v0, v = fdot r0 + gdot v0, f gdot - fdot g = 1.
Units: km, s. Every cited narration block is listed in L3_kepler_propagation.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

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


SC_ = YELLOW                      # the satellite, true anomaly nu
EC_ = "#58c4dd"                   # eccentric anomaly E, auxiliary circle (the course's BLUE accent)
MC_ = GREEN                       # mean anomaly M (the clock)
FC_ = RED                         # the function F(E), tangents, traps
EARTH = "#1f4e79"

MT = 48
MS = 44
TX = 32
TS = 30
SW = 7

PAUSE = 1.5                       # prediction pause (intended silence)
QPAUSE = 2.5                      # quick-check pause (intended silence)
OVL = 0.3

# ----------------------------------------------------------------------------
# math (numpy / scipy only)
# ----------------------------------------------------------------------------
MU = 398600.4418                  # km^3/s^2 (Vallado, constants; as in the lesson)
R_E = 6378.137                    # km

# Molniya 1-93 (Vallado Table 9-4, p. 726): apogee and perigee altitudes, e
ZA, ZP = 38567.0, 1794.0
RP, RA = R_E + ZP, R_E + ZA
A = (RP + RA) / 2
E = (RA - RP) / (RA + RP)
B = A * np.sqrt(1 - E ** 2)
N_MOT = np.sqrt(MU / A ** 3)                                   # Vallado Eq. (2-5)
T_ORB = 2 * np.pi / N_MOT
assert abs(E - 0.692298) < 5e-6                                # matches the table's e
assert abs(T_ORB / 60 - 1440 / 2.005829) < 0.01                # matches the table's n (rev/day)
assert f"{T_ORB / 3600:.1f}" == "12.0" and f"{E:.2f}" == "0.69"


def kepler_M(Ea, e):
    """Kepler's equation, Vallado Eq. (2-6): M = E - e sin E (E -> M needs no iteration)."""
    return Ea - e * np.sin(Ea)


def E_of_M(Mv, e=E):
    """Root of E - e sin E - M with a bracketed root finder (|E - M| <= e). Not the lesson's solver."""
    k, m = divmod(float(Mv), 2 * np.pi)
    if m < 1e-14:
        return 2 * np.pi * k
    return 2 * np.pi * k + brentq(lambda x: kepler_M(x, e) - m, m - e - 1e-12, m + e + 1e-12, xtol=1e-15)


def xy_of_E(Ea, a=A, e=E):
    """Perifocal position from E (Vallado Eq. 2-8; lesson): focus at the origin, periapsis on +x."""
    return np.array([a * (np.cos(Ea) - e), a * np.sqrt(1 - e ** 2) * np.sin(Ea)])


def nu_of_E(Ea, e=E):
    x, y = xy_of_E(Ea, 1.0, e)
    return np.arctan2(y, x) % (2 * np.pi)


for _Ek in np.linspace(0.1, 6.2, 13):                          # r = a (1 - e cos E), Eq. (2-11)
    assert abs(np.linalg.norm(xy_of_E(_Ek)) - A * (1 - E * np.cos(_Ek))) < 1e-6
    _r = np.linalg.norm(xy_of_E(_Ek))                          # the conic r(nu) of lesson 1
    assert abs(_r - A * (1 - E ** 2) / (1 + E * np.cos(nu_of_E(_Ek)))) < 1e-6
    assert abs(E_of_M(kepler_M(_Ek, E)) - _Ek) < 1e-10

# intro: the far half (E from 90 to 270 degrees) takes 1/2 + e/pi of the period
M90 = kepler_M(np.pi / 2, E)
M270 = kepler_M(1.5 * np.pi, E)
FAR = (M270 - M90) / (2 * np.pi)
assert abs(FAR - (0.5 + E / np.pi)) < 1e-12
assert f"{100 * FAR:.0f}" == "72" and f"{FAR * T_ORB / 3600:.1f}" == "8.6"
assert f"{np.degrees(M90):.1f}" == "50.3" and f"{np.degrees(M270):.1f}" == "309.7"
assert f"{np.degrees(E):.1f}" == "39.7"
assert round(np.degrees(M270 - M90)) == 259                    # "about two hundred sixty"
assert np.allclose(xy_of_E(np.pi / 2), [-A * E, B])            # E = 90 deg: end of the minor axis (above the centre)

# chapter 1: a quarter period after perigee
E_Q = E_of_M(np.pi / 2)
NU_Q = nu_of_E(E_Q)
assert f"{np.degrees(NU_Q):.0f}" == "154" and f"{np.degrees(E_Q):.0f}" == "123"
assert f"{T_ORB / 4 / 3600:.1f}" == "3.0"
for _m in (0.0, np.pi):                                         # M = E = nu at perigee and apogee
    assert abs(nu_of_E(E_of_M(_m)) % (2 * np.pi) - _m) < 1e-9

# chapter 1: twelve points equally spaced in time
DOTS_E = [E_of_M(2 * np.pi * k / 12) for k in range(12)]
_arcs = [np.degrees((nu_of_E(DOTS_E[(k + 1) % 12]) - nu_of_E(DOTS_E[k])) % (2 * np.pi)) for k in range(12)]
assert max(_arcs) > 90 and min(_arcs) < 10                     # huge arc at perigee, tiny at apogee
assert abs(sum(_arcs) - 360) < 1e-6

# ch2 example position for the helper-circle picture
E_DEMO = np.radians(115)


# chapter 3: Newton's tangent picture (generic step of Vallado Eq. 2-51, F and F' from the lesson)
def newton_path(F, dF, x0, tol=1e-8, kmax=60):
    xs = [x0]
    for _ in range(kmax):
        x1 = xs[-1] - F(xs[-1]) / dF(xs[-1])
        xs.append(x1)
        if abs(x1 - xs[-2]) < tol:
            break
    return xs


def F_of(e, Mv):
    return (lambda x: kepler_M(x, e) - Mv), (lambda x: 1 - e * np.cos(x))     # lesson: F and its slope


NEWT = newton_path(*F_of(E, M90), M90)
NEWT_DEG = [np.degrees(x) for x in NEWT]
assert len(NEWT) - 1 == 5                                        # five steps to |dE| < 1e-8
assert abs(NEWT[-1] - np.pi / 2) < 1e-12 and abs(NEWT[-1] - NEWT[-2]) < 1e-8 and abs(NEWT[-2] - NEWT[-3]) > 1e-8
assert [f"{d:.1f}" for d in NEWT_DEG[:3]] == ["50.3", "105.0", "91.1"]

E_TRAP, M_TRAP = 0.99, 0.05
TRAP = newton_path(*F_of(E_TRAP, M_TRAP), M_TRAP)
ROOT_TRAP = E_of_M(M_TRAP, E_TRAP)
SLOPE0 = 1 - E_TRAP * np.cos(M_TRAP)
assert abs((1 - E_TRAP) - 0.01) < 1e-12 and 0.010 < SLOPE0 < 0.012           # "one hundredth"
assert f"{np.degrees(TRAP[1]):.0f}" == "255" and f"{np.degrees(ROOT_TRAP):.0f}" == "37"
assert len(TRAP) - 1 == 10 and abs(TRAP[-1] - ROOT_TRAP) < 1e-9               # "ten steps" (same stop rule)

# chapter 3 quick check: 750 deg = two turns + 30 deg
_k, _m = divmod(750.0, 360.0)
assert _k == 2 and _m == 30.0
assert abs(E_of_M(np.radians(750)) - (4 * np.pi + E_of_M(np.radians(30)))) < 1e-12

# chapter 4: hyperbola, e = 2; M doubles, H grows slowly
E_H = 2.0


def H_of_M(Mv, e=E_H):
    return brentq(lambda h: e * np.sinh(h) - h - Mv, 0.0, 50.0, xtol=1e-15)


H10, H20 = H_of_M(10.0), H_of_M(20.0)
assert f"{H10:.1f}" == "2.5" and f"{H20:.1f}" == "3.1"
assert abs(E_H * np.sinh(H10) - H10 - 10) < 1e-9
NU_MAX_H = np.degrees(np.arccos(-1 / E_H))                        # Vallado Eq. (2-29)
assert abs(NU_MAX_H - 120) < 1e-9

# chapter 5: f and g on the Molniya orbit
P_SL = A * (1 - E ** 2)


def state_at(t, t_peri=0.0):
    """Perifocal state at time t (periapsis at t_peri): Kepler's equation + the position from E;
    velocity from lesson 2 (v_P = sqrt(mu/p) [-sin nu, e + cos nu])."""
    Ea = E_of_M(N_MOT * (t - t_peri))
    x, y = xy_of_E(Ea)
    nu = np.arctan2(y, x)
    v = np.sqrt(MU / P_SL) * np.array([-np.sin(nu), E + np.cos(nu)])
    return np.array([x, y]), v, nu


def cross2(a, b):
    return a[0] * b[1] - a[1] * b[0]


def fg(s0, s1):
    """f, g, fdot, gdot from the two states (Vallado Eqs. 2-59 to 2-62, h = r0 x v0)."""
    (r0, v0, _), (r1, v1, _) = s0, s1
    h = cross2(r0, v0)
    return (cross2(r1, v0) / h, cross2(r0, r1) / h, cross2(v1, v0) / h, cross2(r0, v1) / h)


T0_FG = 0.40 * T_ORB                                              # start before apogee
DT_FG = 6 * 3600.0                                                # six hours
S0 = state_at(T0_FG)
H_MOM = cross2(S0[0], S0[1])
assert abs(H_MOM - np.sqrt(MU * P_SL)) < 1e-6 * H_MOM             # h = sqrt(mu p)
for _dt in np.linspace(600, DT_FG, 12):
    _s1 = state_at(T0_FG + _dt)
    _f, _g, _fd, _gd = fg(S0, _s1)
    assert np.allclose(_f * S0[0] + _g * S0[1], _s1[0], rtol=0, atol=1e-6)
    assert np.allclose(_fd * S0[0] + _gd * S0[1], _s1[1], rtol=0, atol=1e-9)
    assert abs(_f * _gd - _fd * _g - 1) < 1e-10                    # Eq. (2-63)
    _dnu = _s1[2] - S0[2]
    _r0, _r1 = np.linalg.norm(S0[0]), np.linalg.norm(_s1[0])
    assert abs(_f - (1 - _r1 / P_SL * (1 - np.cos(_dnu)))) < 1e-9                 # Eq. (2-64)
    assert abs(_g - _r1 * _r0 * np.sin(_dnu) / np.sqrt(MU * P_SL)) < 1e-6
    assert abs(_gd - (1 - _r0 / P_SL * (1 - np.cos(_dnu)))) < 1e-9

# independent check of the analytic states with a numerical integrator (two-body, DOP853)
_sol = solve_ivp(lambda t, x: np.r_[x[2:], -MU * x[:2] / np.linalg.norm(x[:2]) ** 3], (0, DT_FG),
                 np.r_[S0[0], S0[1]], method="DOP853", rtol=1e-12, atol=1e-9)
assert np.linalg.norm(_sol.y[:2, -1] - state_at(T0_FG + DT_FG)[0]) < 1e-3   # km

# round trip with f and g: six hours out, six hours back
S1 = state_at(T0_FG + DT_FG)
_f, _g, _fd, _gd = fg(S0, S1)
R1 = _f * S0[0] + _g * S0[1]
V1 = _fd * S0[0] + _gd * S0[1]
_fb, _gb, _fdb, _gdb = fg((R1, V1, 0), (S0[0], S0[1], 0))
R_BACK = _fb * R1 + _gb * V1
ROUND_ERR_M = np.linalg.norm(R_BACK - S0[0]) * 1e3
assert ROUND_ERR_M < 1e-3                                         # "far below a millimetre"
ROUND_EXP = int(np.floor(np.log10(max(ROUND_ERR_M, 1e-15)))) + 1   # shown as "< 10^k m"
assert 10.0 ** ROUND_EXP > ROUND_ERR_M and ROUND_EXP <= -3


# ----------------------------------------------------------------------------
# number formats and drawing helpers
# ----------------------------------------------------------------------------

def sgn(x, d):
    x = float(np.round(x, d)) + 0.0
    return ("-" if x < 0 else r"\phantom{-}") + f"{abs(x):.{d}f}"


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


def polyline(points, color, sw=5, opacity=1.0):
    m = VMobject(stroke_color=color, stroke_width=sw, stroke_opacity=opacity)
    m.set_points_as_corners([np.asarray(p, float) for p in points])
    return m


def smooth_curve(points, color, sw=5):
    m = VMobject(stroke_color=color, stroke_width=sw)
    m.set_points_smoothly([np.asarray(p, float) for p in points])
    m.audit_ok = True
    return m


def earth_disc(c, r):
    d = Circle(radius=r, color=EC_, stroke_width=4, fill_color=EARTH, fill_opacity=1).move_to(c)
    d.audit_ok = True
    return d


def clip_runs(pts, box, pad=0.06):
    x0, x1, y0, y1 = box[0] + pad, box[1] - pad, box[2] + pad, box[3] - pad
    runs, cur = [], []
    for p in pts:
        if x0 <= p[0] <= x1 and y0 <= p[1] <= y1:
            cur.append(p)
        else:
            if len(cur) > 1:
                runs.append(cur)
            cur = []
    if len(cur) > 1:
        runs.append(cur)
    return runs


def arc_pts(c, r, a0, a1, n=40):
    return [c + r * np.array([np.cos(t), np.sin(t), 0]) for t in np.linspace(a0, a1, n)]


# screen map of the Molniya orbit: ellipse centre OC, Earth at the focus, periapsis to the right
S_K = 2.45 / A                                   # scene units per km
OC = np.array([LX - 0.05, -0.3, 0.0])
FOC = OC + np.array([A * E * S_K, 0, 0])
R_EARTH_S = R_E * S_K
A_S = A * S_K


def opt(xy):
    """Perifocal km -> scene point."""
    return FOC + np.array([xy[0] * S_K, xy[1] * S_K, 0.0])


def sat_pt(Ea):
    return opt(xy_of_E(Ea))


def circ_pt(Ea):
    return OC + A_S * np.array([np.cos(Ea), np.sin(Ea), 0])


assert OC[0] - A_S > CX0 + 0.3 and OC[0] + A_S < SPLIT - GUTTER and OC[1] + A_S < CY1 and OC[1] - A_S > CY0


class Lecture(LectureScene):
    lecture_id = "m03.L3"
    title = "Kepler's equation and propagation"

    # -- checks (as in M01 and M02) ----------------------------------------------------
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

    # -- timing helpers (as in M01 and M02) ----------------------------------------------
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
        self.ch_clock()
        self.ch_kepler()
        self.ch_newton()
        self.ch_hyperbola()
        self.ch_fg()
        self.ch_recap()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def orbit(self, color=GREY_B, sw=5):
        earth = earth_disc(FOC, R_EARTH_S)
        pts = [sat_pt(x) for x in np.linspace(0, 2 * np.pi, 241)]
        return earth, smooth_curve(pts, color, sw)

    def sat_dot(self, getE, color=SC_):
        return always_redraw(lambda: Dot(sat_pt(getE()), radius=0.13, color=color))

    def aux_circle(self):
        c = DashedVMobject(Circle(radius=A_S, color=EC_, stroke_width=4).move_to(OC), num_dashes=60)
        c.audit_ok = True
        for x in c.get_family():
            x.audit_ok = True
        return c

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 3 · about 10 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.mark_small(card[0])

        earth, orb = self.orbit(YELLOW)
        tag = VGroup(Text("Molniya 1-93", font_size=TS, color=YELLOW),
                     MathTex(r"e = 0.69", font_size=MS, color=YELLOW)).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        tag.move_to([RX, 1.9, 0])
        alts = VGroup(MathTex(r"\text{perigee: } 1794\ \mathrm{km}", font_size=MS),
                      MathTex(r"\text{apogee: } 38\,567\ \mathrm{km}", font_size=MS)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to([RX, 0.2, 0])
        note = Text("altitudes, Vallado Table 9-4", font_size=TS, color=GREY_B).move_to([RX, -1.1, 0])
        lp = Text("perigee", font_size=TS, color=GREY_B).next_to(sat_pt(0), RIGHT, buff=0.3)
        la = Text("apogee", font_size=TS, color=GREY_B).next_to(sat_pt(np.pi), RIGHT, buff=0.3).shift(0.12 * UP)
        txt = ("Welcome to lesson three. The Soviet Union used Molniya orbits for communications over its far "
               "northern lands. The orbit is a long ellipse, with its high point over Russia.")
        with self.S(txt, cite="Vallado §9.9.2, p. 714; §9.9.3, p. 725; Table 9-4, p. 726") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeOut(card), FadeIn(earth), FadeIn(tag), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Create(orb), FadeIn(alts), FadeIn(note), FadeIn(lp), FadeIn(la), run_time=2.0)

        tt = ValueTracker(0.0)
        dot = self.sat_dot(lambda: E_of_M(2 * np.pi * tt.get_value()))
        far = Polygon(*[sat_pt(x) for x in np.linspace(np.pi / 2, 1.5 * np.pi, 80)], stroke_width=0,
                      fill_color=YELLOW, fill_opacity=0.25)
        far.audit_ok = True
        big = MathTex(rf"{100 * FAR:.0f}\,\%\ \text{{of the time}}", font_size=56, color=YELLOW).move_to([RX, 0.9, 0])
        hrs = MathTex(rf"{FAR * T_ORB / 3600:.1f}\ \mathrm{{h}}\ \text{{of}}\ {T_ORB / 3600:.1f}\ \mathrm{{h}}",
                      font_size=MS).move_to([RX, -0.3, 0])
        fl = Text("far half", font_size=TS, color=YELLOW).move_to(OC + np.array([-0.9, -0.55, 0]))
        txt = ("Watch it move. It rushes through perigee, then it hangs near apogee for hours. Let's compute it. "
               "It spends seventy two percent of each twelve hour orbit on the far half.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(dot)], keep=[earth, orb, lp, la], rt=1.0)
            self.play(tt.animate.set_value(1.0), run_time=max(2.0, T[2][0] - 1.2), rate_func=linear)
            self.at(t, T[3][0])
            self.play(FadeIn(far), FadeIn(fl), run_time=1.2)
            self.play(FadeIn(big), FadeIn(hrs), run_time=1.2)

        qm = MathTex(r"\text{where at time } t\,?", font_size=56, color=YELLOW).move_to([RX, -1.6, 0])
        with self.S("So how do you predict where it is, at any time?", tone="question") as t:
            self.seq(t, [(FadeIn(qm), 1.0)])

        # where we are ------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module three, lesson three. Frames and time come next. In Module four, perturbations "
               "such as J2 enter the picture.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[2], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Circumscribe(mods[3], color=YELLOW, stroke_width=5, buff=0.1), run_time=1.6)

        # recap of L2 -----------------------------------------------------------
        h_back = band_title("From lesson 2")
        th = self.l2_thumbs()
        txt = ("Here is a quick look back at lesson two. Six numbers fix the state, either as position and velocity, or "
               "as six orbital elements. In the two body problem, five of them stay fixed. Only the true anomaly, "
               "nu, changes.")
        with self.S(txt, cite="Vallado §2.4, p. 95; §2.3.1, p. 80") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            self.at(t, max(0.0, T[1][0] - 0.2))
            self.play(FadeIn(th[0], scale=0.9), run_time=1.0)
            self.at(t, max(0.0, T[2][0] - 0.2))
            self.play(FadeIn(th[1], scale=0.9), run_time=1.0)
            self.play(th[1].tracker.animate.set_value(1.0), run_time=max(1.0, t.remaining - 0.4), rate_func=linear)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ turn a time into a place with Kepler's equation", font_size=MS),
            Tex(r"2 $\,\cdot\,$ solve it with Newton, even for thin ellipses", font_size=MS),
            Tex(r"3 $\,\cdot\,$ propagate a state with $f$ and $g$, and check it", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        if goals.width > CX1 - CX0 - 0.3:
            goals.scale_to_fit_width(CX1 - CX0 - 0.3)
            self.mark_small(goals)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, use Kepler's equation to turn a time into a place on "
               "the orbit. Second, solve it with Newton's method, even for thin ellipses. And third, propagate a "
               "state with f and g, and check the result.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["A clock for the orbit", "Kepler's equation", "Newton's method and its trap",
                        "Hyperbolas", "Propagation with f and g", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l2_thumbs(self):
        # 1: state vector <-> six elements
        rv = MathTex(r"(\mathbf r,\ \mathbf v)", font_size=56)
        coe = MathTex(r"(a,\ e,\ i,\ \Omega,\ \omega,\ \nu)", font_size=56)
        arr = MathTex(r"\Longleftrightarrow", font_size=56)
        row = VGroup(rv, arr, coe).arrange(RIGHT, buff=0.35).move_to([0, 1.7, 0])
        six = Text("six numbers either way", font_size=TS, color=GREY_B).next_to(row, DOWN, buff=0.3)
        g1 = VGroup(row, six)
        # 2: only nu moves
        s = 0.9 / A
        c0 = np.array([-1.6, -1.35, 0])
        f0 = c0 + np.array([A * E * s, 0, 0])
        ell = smooth_curve([f0 + s * np.array([*xy_of_E(x), 0]) for x in np.linspace(0, 2 * np.pi, 121)], GREY_B, 4)
        tr = ValueTracker(0.0)
        ear = earth_disc(f0, R_E * s)
        dot = always_redraw(lambda: Dot(f0 + s * np.array([*xy_of_E(E_of_M(2 * np.pi * tr.get_value())), 0]),
                                        radius=0.11, color=SC_))
        lab = VGroup(MathTex(r"a,\ e,\ i,\ \Omega,\ \omega:\ \text{fixed}", font_size=MS),
                     MathTex(r"\nu:\ \text{moves}", font_size=MS, color=SC_)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to([2.6, -1.35, 0])
        g2 = VGroup(VGroup(ell, ear, lab), dot)
        g2.tracker = tr
        return [g1, g2]

    # ==================================================================
    # 1 · A clock for the orbit
    # ==================================================================
    def ch_clock(self):
        h = self.heading("1 · A clock for the orbit")
        earth, orb = self.orbit()
        have = MathTex(r"r(\nu)\ \checkmark", font_size=MT).move_to([RX, 2.0, 0])
        need = MathTex(r"\nu(t)\ ?", font_size=MT, color=SC_).move_to([RX, 0.9, 0])
        law = Text("equal areas in equal times", font_size=TX).move_to([RX, -0.3, 0])
        txt = ("Lesson one gave you the shape, r as a function of nu. It did not say when the satellite gets where. "
               "For that, Kepler used his second law. Equal areas in equal times.")
        with self.S(txt, cite="Vallado §2.2, p. 43, Eq. (2-2)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(earth), Create(orb), FadeIn(have)], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(need), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(law), run_time=1.0)

        dots = VGroup(*[Dot(sat_pt(x), radius=0.12, color=SC_) for x in DOTS_E])
        twelve = Text("12 points, equal time steps", font_size=TX, color=SC_).move_to([RX, -1.5, 0])
        with self.S("Before I show them. Take twelve points, equally spaced in time. Where do they crowd together?",
                    tone="question") as t:
            self.seq(t, [(FadeIn(twelve), 1.0)])
        self.wait(PAUSE)

        seg = smooth_curve([sat_pt(x) for x in np.linspace(DOTS_E[0], DOTS_E[1], 40)], RED, 8)
        crowd = Text("crowded", font_size=TS, color=SC_).move_to(sat_pt(np.pi) + np.array([1.25, 0.0, 0]))
        wide = Text("one step", font_size=TS, color=RED).move_to(sat_pt(DOTS_E[1] / 2) + np.array([0.75, 0.55, 0]))
        txt = ("Near apogee. Out there the satellite is slow, so the points bunch up. Near perigee, one step covers "
               "a huge arc. So nu does not grow evenly with time.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.15), run_time=1.8)
            self.play(FadeIn(crowd), run_time=0.8)
            self.at(t, T[2][0])
            self.play(Create(seg), FadeIn(wide), run_time=1.2)

        circ = self.aux_circle()
        ma = MathTex(r"M = n\,(t - t_p)", font_size=MT, color=MC_).move_to([RX, 1.9, 0])
        nm = MathTex(r"n = \sqrt{\mu/a^3}", font_size=MT, color=MC_).move_to([RX, 0.7, 0])
        txt = ("So Kepler introduced an angle that does grow evenly. The mean anomaly, M, grows at a fixed rate, "
               "the mean motion n. And n depends only on the semi-major axis. M is zero at perigee.")
        with self.S(txt, cite="Vallado §2.2, pp. 45–46, Eqs. (2-4) to (2-6)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ma)], keep=[h, earth, orb], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(nm), run_time=1.0)

        tt = ValueTracker(0.0)
        hand = always_redraw(lambda: Line(OC, OC + A_S * np.array([np.cos(2 * np.pi * tt.get_value()),
                                                                    np.sin(2 * np.pi * tt.get_value()), 0]),
                                          color=MC_, stroke_width=7))
        tip = always_redraw(lambda: Dot(OC + A_S * np.array([np.cos(2 * np.pi * tt.get_value()),
                                                             np.sin(2 * np.pi * tt.get_value()), 0]),
                                        radius=0.12, color=MC_))
        sat = self.sat_dot(lambda: E_of_M(2 * np.pi * tt.get_value()))
        cl = VGroup(Text("M: time, as an angle", font_size=TX, color=MC_),
                    Text("one turn per orbit", font_size=TX, color=MC_)).arrange(DOWN, buff=0.2).move_to([RX, -1.0, 0])
        txt = ("In plain words, M is a clock hand. It turns at a steady rate, once per orbit, on a circle of radius "
               "a. It is not a direction in space. It is time, written as an angle.")
        with self.S(txt, cite="Vallado §2.2, p. 46", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(Create(circ), FadeIn(hand), FadeIn(tip), FadeIn(sat), run_time=1.2)
            self.play(FadeIn(cl), tt.animate.set_value(1.0), run_time=max(2.0, t.remaining - 0.5), rate_func=linear)

        both = MathTex(r"M = \nu = 0^\circ,\ 180^\circ", font_size=MT).move_to([RX, -2.3, 0])
        txt = ("M and nu agree at perigee, and again at apogee. That is zero degrees, and one hundred eighty. In "
               "between, they drift apart.")
        with self.S(txt, cite="Vallado §2.2, p. 46") as t:
            T = self.sent_times(t, txt)
            self.play(tt.animate.set_value(1.5), FadeIn(both), run_time=2.5, rate_func=smooth)
            self.at(t, T[1][0])
            self.play(tt.animate.set_value(1.62), run_time=max(1.0, t.remaining - 0.4), rate_func=smooth)

        qq = MathTex(r"t = T/4:\quad M = \,?", font_size=MT, color=MC_).move_to([RX, -2.3, 0])
        with self.S("Time for a quick check. A quarter period after perigee, what is M?", tone="question") as t:
            self.swap([FadeIn(qq)], keep=[h, earth, orb, circ, hand, tip, sat, ma, nm], rt=1.0)
            self.play(tt.animate.set_value(2.0), run_time=max(0.5, min(1.2, t.remaining - 0.2)))
        self.wait(QPAUSE)

        nu_line = Line(FOC, sat_pt(E_Q), color=SC_, stroke_width=5)
        ans = VGroup(MathTex(r"M = 90^\circ", font_size=MT, color=MC_),
                     MathTex(rf"\nu = {np.degrees(NU_Q):.0f}^\circ", font_size=MT, color=SC_)
                     ).arrange(RIGHT, buff=0.8).move_to([RX, -2.3, 0])
        nu_arc = smooth_curve(arc_pts(FOC, 0.85, 0, NU_Q), SC_, 5)
        txt = ("Ninety degrees, just a quarter turn of the clock. But the satellite is already at one hundred fifty "
               "four degrees of true anomaly.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ans[0])], keep=[h, earth, orb, circ, hand, tip, sat, ma, nm], rt=0.8)
            self.play(tt.animate.set_value(2.25), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Create(nu_line), Create(nu_arc), FadeIn(ans[1]), run_time=1.5)
            with self.key_after(t, "M grows evenly with time. Nu does not.", cite="Vallado §2.2, pp. 45–46, Eq. (2-6)") as t2:
                self.seq(t2, [(Indicate(ans[0], color=MC_, scale_factor=1.1), 1.2)])

    # ==================================================================
    # 2 · Kepler's equation
    # ==================================================================
    def ch_kepler(self):
        h = self.heading("2 · Kepler's equation")
        earth, orb = self.orbit()
        circ = self.aux_circle()
        Et = ValueTracker(E_DEMO)
        sat = self.sat_dot(lambda: Et.get_value())
        proj = always_redraw(lambda: DashedLine(sat_pt(Et.get_value()), circ_pt(Et.get_value()), color=WHITE,
                                                stroke_width=4, dash_length=0.1))
        cdot = always_redraw(lambda: Dot(circ_pt(Et.get_value()), radius=0.11, color=EC_))
        rad = always_redraw(lambda: Line(OC, circ_pt(Et.get_value()), color=EC_, stroke_width=5))
        e_arc = always_redraw(lambda: smooth_curve(arc_pts(OC, 0.55, 0, Et.get_value()), EC_, 5))
        e_lab = always_redraw(lambda: MathTex("E", font_size=MS, color=EC_).move_to(
            OC + 0.95 * np.array([np.cos(Et.get_value() / 2), np.sin(Et.get_value() / 2), 0])))
        cen = Dot(OC, radius=0.08, color=WHITE)
        lab_c = Text("helper circle, radius a", font_size=TS, color=EC_).move_to([RX, 1.9, 0])
        lab_e = Text("E: eccentric anomaly", font_size=TS, color=EC_).move_to([RX, 0.9, 0])
        txt = ("To connect M and nu, draw a helper circle. It has radius a, around the centre of the ellipse. Move "
               "the satellite straight out, perpendicular to the long axis, onto the circle. Seen from the centre, "
               "that point sits at the angle E, the eccentric anomaly.")
        with self.S(txt, cite="Vallado §2.2, p. 44, Fig. 2-2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(earth), FadeIn(orb), FadeIn(sat)], rt=1.0)
            self.play(Create(circ), FadeIn(cen), FadeIn(lab_c), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Create(proj), FadeIn(cdot), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Create(rad), FadeIn(e_arc), FadeIn(e_lab), FadeIn(lab_e), run_time=1.5)

        fx = VGroup(MathTex(r"x = a\,(\cos E - e)", font_size=MT),
                    MathTex(r"y = a\sqrt{1-e^2}\,\sin E", font_size=MT),
                    MathTex(r"r = a\,(1 - e\cos E)", font_size=MT, color=SC_)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to([RX, 0.6, 0])
        axes = VGroup(arrow2(FOC, FOC + 1.2 * RIGHT, WHITE, 5, 0.18), arrow2(FOC, FOC + 1.2 * UP, WHITE, 5, 0.18))
        ax_l = VGroup(MathTex("x", font_size=MS).next_to(axes[0].get_end(), DOWN, buff=0.12),
                      MathTex("y", font_size=MS).next_to(axes[1].get_end(), RIGHT, buff=0.12))
        txt = ("In terms of E, the position is simple. Measure one coordinate along the long axis from Earth, and one "
               "across it. Both come straight from cosine E and sine E. And the distance r is the semi-major axis, "
               "times one minus e cosine E.")
        with self.S(txt, cite="Vallado §2.2, pp. 47–48, Eqs. (2-8), (2-11)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(axes), FadeIn(ax_l)], keep=[h, earth, orb, circ, cen, sat, proj, cdot, rad, e_arc, e_lab],
                      rt=1.0)
            self.at(t, T[1][0])
            self.play(Write(fx[0]), Write(fx[1]), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Write(fx[2]), run_time=1.2)
            self.play(Et.animate.set_value(np.radians(150)), run_time=max(1.0, t.remaining - 0.4))

        def sector():
            Ev = Et.get_value()
            pts = [FOC] + [sat_pt(x) for x in np.linspace(0, Ev, 60)]
            p = Polygon(*pts, stroke_width=0, fill_color=SC_, fill_opacity=0.35)
            p.audit_ok = True
            return p
        sec = always_redraw(sector)
        area = MathTex(r"\text{area} = \tfrac{ab}{2}\,(E - e\sin E)", font_size=MT).move_to([RX, 1.6, 0])
        kep = MathTex(r"M = E - e\sin E", font_size=64, color=MC_).move_to([RX, 0.0, 0])
        box = SurroundingRectangle(kep, color=MC_, buff=0.2, stroke_width=5)
        txt = ("Now the area. Seen from Earth, the region swept since perigee grows like E minus e sine E. By Kepler's "
               "second law, time grows in step with that area. Scale it to one full turn, and you get Kepler's "
               "equation.")
        with self.S(txt, cite="Vallado §2.2, pp. 43–45, Eqs. (2-2), (2-4)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(area)], keep=[h, earth, orb, circ, cen, sat, proj, cdot, rad, e_arc, e_lab], rt=1.0)
            Et.set_value(0.02)
            self.add(sec)
            self.play(Et.animate.set_value(np.radians(130)), run_time=2.5)
            self.at(t, T[2][0])
            self.play(Write(kep), run_time=1.5)
            self.play(Create(box), run_time=0.8)

        txt = "M equals E minus e sine E. That is Kepler's equation."
        gap = MathTex(r"E - M = e\sin E", font_size=MT, color=GREY_B).move_to([RX, -1.6, 0])
        with self.S(txt, cite="Vallado §2.2, pp. 45–46, Eqs. (2-4), (2-6)", tone="key") as t:
            self.seq(t, [(Indicate(kep, color=MC_, scale_factor=1.08), 1.5)])

        txt = ("In plain words, M trails E by e sine E. That gap is zero at perigee and at apogee, and largest in "
               "between.")
        with self.S(txt, tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(FadeIn(gap), run_time=1.0)
            self.at(t, T[1][0])
            self.play(Et.animate.set_value(np.pi), run_time=max(1.0, t.remaining - 0.4))

        # worked example: the far half
        m90 = MathTex(rf"E = 90^\circ:\ M = 90^\circ - {np.degrees(E):.1f}^\circ = {np.degrees(M90):.1f}^\circ",
                      font_size=MS).move_to([RX, 1.6, 0])
        m270 = MathTex(rf"E = 270^\circ:\ M = {np.degrees(M270):.1f}^\circ", font_size=MS).move_to([RX, 0.6, 0])
        frac = MathTex(rf"\frac{{{np.degrees(M270):.1f} - {np.degrees(M90):.1f}}}{{360}} = {FAR:.2f}",
                       font_size=MT, color=YELLOW).move_to([RX, -0.8, 0])
        for m in (m90, m270):
            if m.width > RBOX[1] - RBOX[0] - 0.2:
                m.scale_to_fit_width(RBOX[1] - RBOX[0] - 0.2)
                self.mark_small(m)
        far = Polygon(*[sat_pt(x) for x in np.linspace(np.pi / 2, 1.5 * np.pi, 80)], stroke_width=0,
                      fill_color=YELLOW, fill_opacity=0.25)
        far.audit_ok = True
        txt = ("Let's check the Molniya number from the start. The far half begins where E is ninety degrees. There, "
               "M is ninety degrees minus e, in radians, so about fifty degrees. By symmetry it ends near three "
               "hundred ten. That is about two hundred sixty degrees out of three hundred sixty. Seventy two percent.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(far)], keep=[h, earth, orb, circ, cen, sat, proj, cdot, rad, e_arc, e_lab], rt=1.0)
            self.play(Et.animate.set_value(np.pi / 2), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(m90), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Et.animate.set_value(1.5 * np.pi), FadeIn(m270), run_time=1.8)
            self.at(t, T[4][0])
            self.play(FadeIn(frac), run_time=1.2)

        easy = MathTex(r"E \;\longrightarrow\; M:\ \text{evaluate}", font_size=MT, color=GREEN).move_to([RX, 1.6, 0])
        hard = MathTex(r"M \;\longrightarrow\; E:\ \text{iterate}", font_size=MT, color=FC_).move_to([RX, 0.4, 0])
        txt = ("Notice the direction. E to M is easy, you just evaluate. But you usually know M from the clock, and "
               "you need E. That direction is transcendental. No algebra solves it, so you iterate.")
        with self.S(txt, cite="Vallado §2.2.5, p. 63; §2.3, p. 79") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(easy)], keep=[h, earth, orb, circ, cen, sat, proj, cdot, rad, e_arc, e_lab], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(hard), run_time=1.0)

        half = Text("ν, E, M: same half of the orbit", font_size=TS).move_to([RX, -1.0, 0])
        d5 = Text("ν from E: derivation D5", font_size=TS, color=GREY_B).move_to([RX, -2.0, 0])
        txt = ("Once you have E, nu follows from a half angle formula. You derive it yourself, in derivation D five. "
               "Nu, E and M always lie in the same half of the orbit.")
        with self.S(txt, cite="Vallado §2.2, p. 47") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(d5), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(half), run_time=1.0)

        qq = MathTex(r"e = 0:\quad M \;?\; E", font_size=MT, color=MC_).move_to([RX, 0.4, 0])
        kep2 = MathTex(r"M = E - e\sin E", font_size=MT, color=MC_).move_to([RX, 1.6, 0])
        with self.S("Time for a quick check. For a circular orbit, how are M and E related?", tone="question") as t:
            self.swap([FadeIn(kep2), FadeIn(qq)], keep=[h], rt=1.0)
        self.wait(QPAUSE)

        ce = Circle(radius=2.2, color=GREY_B, stroke_width=5).move_to([LX, -0.3, 0])
        ce_t = ValueTracker(0.0)
        cd = always_redraw(lambda: Dot(ce.get_center() + 2.2 * np.array([np.cos(ce_t.get_value()),
                                                                         np.sin(ce_t.get_value()), 0]),
                                       radius=0.13, color=SC_))
        eq = MathTex(r"M = E", font_size=64, color=MC_).move_to([RX, -1.0, 0])
        txt = "They are equal. With e equal to zero the correction vanishes, and no iteration is needed."
        with self.S(txt, cite="Vallado §2.3.1, p. 81") as t:
            self.swap([FadeIn(ce), FadeIn(cd)], keep=[h, kep2, qq], rt=0.8)
            self.play(FadeIn(eq), ce_t.animate.set_value(PI), run_time=max(1.0, min(2.5, t.remaining - 0.3)))
            with self.key_after(t, "Kepler's equation turns E into time. Going back, from time to E, needs iteration.",
                                cite="Vallado §2.2, p. 45, Eq. (2-4); §2.2.5, p. 63") as t2:
                self.seq(t2, [(Indicate(kep2, color=MC_, scale_factor=1.08), 1.3)])

    # ==================================================================
    # 3 · Newton's method and its trap
    # ==================================================================
    def f_axes(self, ymin, ymax, ystep):
        ax = Axes(x_range=[0, 2 * np.pi, np.pi / 2], y_range=[ymin, ymax, ystep], x_length=7.4, y_length=4.2,
                  axis_config={"stroke_width": 4, "color": GREY_B, "include_ticks": True, "tick_size": 0.08},
                  tips=False).move_to([-2.25, -0.2, 0])
        xl = VGroup(*[MathTex(s, font_size=MS, color=GREY_B).next_to(ax.c2p(v, ymin), DOWN, buff=0.15)
                      for s, v in ((r"0^\circ", 0), (r"180^\circ", np.pi), (r"360^\circ", 2 * np.pi))])
        el = MathTex("E", font_size=MS, color=EC_).next_to(ax.c2p(2 * np.pi, 0), UR, buff=0.12)
        return ax, VGroup(xl, el)

    def tangent(self, ax, F, dF, x0, color=FC_):
        y0 = F(x0)
        x1 = x0 - y0 / dF(x0)
        ln = Line(ax.c2p(x0, y0), ax.c2p(x1, 0), color=color, stroke_width=5)
        drop = DashedLine(ax.c2p(x0, 0), ax.c2p(x0, y0), color=GREY_B, stroke_width=4, dash_length=0.08) \
            if abs(y0) > 0.05 else VGroup()
        return VGroup(drop, ln, Dot(ax.c2p(x0, y0), radius=0.09, color=color)), x1

    def ch_newton(self):
        h = self.heading("3 · Newton's method and its trap")
        F, dF = F_of(E, M90)
        ax, labs = self.f_axes(-1.5, 6.0, 1.5)
        curve = ax.plot(F, x_range=[0, 2 * np.pi], color=FC_, stroke_width=5)
        curve.audit_ok = True
        fdef = MathTex(r"F(E) = E - e\sin E - M", font_size=MS).move_to([4.35, 2.2, 0])
        if fdef.width > 4.3:
            fdef.scale_to_fit_width(4.3)
            self.mark_small(fdef)
        goal = MathTex(r"F(E) = 0\ ?", font_size=MT, color=FC_).move_to([4.35, 1.2, 0])
        root = Dot(ax.c2p(np.pi / 2, 0), radius=0.12, color=EC_)
        txt = ("To get E from M, the book recommends Newton's method, because it converges fast. Define F of E as E "
               "minus e sine E, minus M. You want the E where F is zero.")
        with self.S(txt, cite="Vallado §2.2.5, pp. 63–65") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(ax), FadeIn(labs)], rt=1.0)
            self.at(t, T[1][0])
            self.play(Write(fdef), Create(curve), run_time=1.8)
            self.at(t, T[2][0])
            self.play(FadeIn(goal), FadeIn(root), run_time=1.0)

        slope = MathTex(r"F'(E) = 1 - e\cos E", font_size=MS, color=FC_).move_to([4.35, 1.2, 0])
        if slope.width > 4.3:
            slope.scale_to_fit_width(4.3)
            self.mark_small(slope)
        tg0, _ = self.tangent(ax, F, dF, NEWT[0])
        e0 = MathTex(r"E_0", font_size=MS, color=FC_).next_to(ax.c2p(NEWT[0], 0), UP, buff=0.15)
        e1 = MathTex(r"E_1", font_size=MS, color=FC_).next_to(ax.c2p(NEWT[1], 0), UP, buff=0.15)
        txt = ("Newton uses the slope. The slope of F is one minus e cosine E. From your current estimate, follow "
               "the tangent line down to zero. That crossing is your next estimate.")
        with self.S(txt, cite="Vallado §2.2.5, pp. 64–65, Eq. (2-51)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(slope)], keep=[h, ax, labs, curve, fdef, root], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(tg0[0]), FadeIn(tg0[2]), FadeIn(e0), run_time=1.0)
            self.play(Create(tg0[1]), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(e1), run_time=0.8)

        rows = [MathTex(rf"E_{k} = {NEWT_DEG[k]:.{1 if k < 2 else (1 if k == 2 else 4)}f}^\circ", font_size=MS)
                for k in range(5)]
        tab = VGroup(*rows).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([4.35, -0.35, 0])
        stop = MathTex(r"5\ \text{steps:}\ |\Delta E| < 10^{-8}", font_size=MS, color=EC_).move_to([4.35, -2.6, 0])
        for m in (stop,):
            if m.width > 4.4:
                m.scale_to_fit_width(4.4)
                self.mark_small(m)
        tgs = [self.tangent(ax, F, dF, NEWT[k])[0] for k in range(1, 3)]
        d6 = Text("the exact step: derivation D6", font_size=TS, color=GREY_B).move_to([4.35, 2.2, 0])
        if d6.width > 4.4:
            d6.scale_to_fit_width(4.4)
            self.mark_small(d6)
        txt = ("Let's run it from E equal to M. Fifty degrees, then one hundred five, then ninety one. After five "
               "steps, the change is below ten to the minus eight. The exact update is yours to write, in "
               "derivation D six.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(rows[0]), FadeIn(rows[1])], keep=[h, ax, labs, curve, root, tg0], rt=1.0)
            self.play(FadeOut(tg0), FadeIn(tgs[0]), FadeIn(rows[2]), run_time=1.2)
            self.play(FadeOut(tgs[0]), FadeIn(tgs[1]), FadeIn(rows[3]), FadeIn(rows[4]), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(stop), Indicate(root, color=EC_, scale_factor=1.5), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(d6), run_time=1.0)

        # the trap
        F2, dF2 = F_of(E_TRAP, M_TRAP)
        ax2, labs2 = self.f_axes(-0.5, 2.0, 0.5)
        x_top = brentq(lambda x: F2(x) - 2.0, 0.5, 4.0)
        curve2 = ax2.plot(F2, x_range=[0, x_top], color=FC_, stroke_width=5)
        curve2.audit_ok = True
        par = VGroup(MathTex(r"e = 0.99", font_size=MT, color=FC_),
                     MathTex(r"M = 0.05\ \mathrm{rad}", font_size=MT)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        par.move_to([4.35, 1.6, 0])
        txt = "Now make the ellipse very thin. e is zero point nine nine, and M is just zero point zero five radians."
        with self.S(txt) as t:
            self.swap([FadeIn(ax2), FadeIn(labs2), FadeIn(par)], keep=[h], rt=1.0)
            self.seq(t, [(Create(curve2), 1.5)])
        with self.S("What does the first Newton step do?", tone="question") as t:
            pass
        self.wait(PAUSE)

        tgt, x1 = self.tangent(ax2, F2, dF2, TRAP[0])
        assert abs(x1 - TRAP[1]) < 1e-12
        root2 = Dot(ax2.c2p(ROOT_TRAP, 0), radius=0.12, color=EC_)
        land = MathTex(rf"E_1 = {np.degrees(TRAP[1]):.0f}^\circ", font_size=MS, color=FC_).move_to([4.35, 0.2, 0])
        rt_ = MathTex(rf"\text{{root}} = {np.degrees(ROOT_TRAP):.0f}^\circ", font_size=MS, color=EC_).move_to([4.35, -0.8, 0])
        sl = MathTex(r"F'(0) = 1 - e = 0.01", font_size=MS, color=FC_).move_to([4.35, -1.8, 0])
        if sl.width > 4.4:
            sl.scale_to_fit_width(4.4)
            self.mark_small(sl)
        txt = ("Newton's first step flies far off. At perigee the slope is one minus e, just zero point zero one. "
               "The tangent is almost flat. So the next estimate lands at two hundred fifty five degrees. But the "
               "root is at thirty seven.")
        with self.S(txt, cite="Vallado §2.2.5, p. 65") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(sl), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(tgt[2]), Create(tgt[1]), run_time=2.0)
            self.at(t, T[3][0])
            self.play(FadeIn(land), run_time=0.8)
            self.at(t, T[4][0])
            self.play(FadeIn(root2), FadeIn(rt_), run_time=1.0)

        n11 = MathTex(rf"{len(TRAP) - 1}\ \text{{steps}}", font_size=MT, color=FC_).move_to([4.35, -2.6, 0])
        hard = Text("hard: small M, e near 1", font_size=TS, color=FC_).move_to([4.35, 2.2, 0])
        if hard.width > 4.4:
            hard.scale_to_fit_width(4.4)
            self.mark_small(hard)
        txt = ("Newton assumes that F is almost straight between the estimate and the root. Here it is not. From "
               "this start, it needs ten steps. The book's iteration map shows the same hard region, small M with e "
               "near one.")
        with self.S(txt, cite="Vallado §2.2.5, p. 65; p. 74, Fig. 2-10") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(n11)], keep=[h, ax2, labs2, curve2, tgt, root2, land, rt_, sl], rt=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(hard), run_time=1.0)

        task = VGroup(Text("your design task:", font_size=TS, color=YELLOW),
                      Text("a start value that is safe", font_size=TS, color=YELLOW),
                      Text("for every M and e", font_size=TS, color=YELLOW)).arrange(DOWN, buff=0.15)
        if task.width > 4.4:
            task.scale_to_fit_width(4.4)
            self.mark_small(task)
        task.move_to([4.35, 0.6, 0])
        txt = ("So the start value matters. Look at where F curves up, and where it curves down. Then choose a start "
               "that is safe for every M and e. That is your design task in the lesson.")
        with self.S(txt) as t:
            self.swap([FadeIn(task)], keep=[h, ax2, labs2, curve2, root2], rt=1.0)

        guards = VGroup(Text("1 · reduce M to one turn", font_size=TS),
                        Text("2 · stop: step < tolerance", font_size=TS),
                        Text("3 · cap the number of steps", font_size=TS)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        guards.move_to([4.35, -1.5, 0])
        if guards.width > 4.5:
            guards.scale_to_fit_width(4.5)
            self.mark_small(guards)
        txt = ("Two more guards. Reduce M to one revolution before you start, and add the turns back at the end. "
               "And stop when the step falls below a tolerance. The lesson also asks you to cap the number of steps.")
        with self.S(txt, cite="Vallado §2.2.5, p. 65") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(guards[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(guards[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(guards[2]), run_time=1.0)

        # quick check: 750 degrees
        cc = np.array([LX, -0.3, 0])
        dial = Circle(radius=2.2, color=GREY_B, stroke_width=5).move_to(cc)
        q = MathTex(r"M = 750^\circ", font_size=64, color=MC_).move_to([RX, 1.2, 0])
        qq = MathTex(r"\text{iterate on } M = \,?", font_size=MT).move_to([RX, -0.2, 0])
        with self.S("Time for a quick check. M is seven hundred fifty degrees. Which M do you iterate on?",
                    tone="question") as t:
            self.swap([FadeIn(dial), FadeIn(q), FadeIn(qq)], keep=[h], rt=1.0)
        self.wait(QPAUSE)

        ang = ValueTracker(0.0)
        hand = always_redraw(lambda: Line(cc, cc + 2.2 * np.array([np.cos(ang.get_value()), np.sin(ang.get_value()), 0]),
                                          color=MC_, stroke_width=7))
        a30 = MathTex(r"750^\circ = 2 \cdot 360^\circ + 30^\circ", font_size=MT, color=MC_).move_to([RX, -0.2, 0])
        if a30.width > RBOX[1] - RBOX[0] - 0.2:
            a30.scale_to_fit_width(RBOX[1] - RBOX[0] - 0.2)
            self.mark_small(a30)
        back = Text("solve at 30°, then add two turns to E", font_size=TS).move_to([RX, -1.5, 0])
        if back.width > RBOX[1] - RBOX[0] - 0.2:
            back.scale_to_fit_width(RBOX[1] - RBOX[0] - 0.2)
            self.mark_small(back)
        txt = "Thirty degrees. Take off two full turns, solve, and then add the two turns back to the eccentric anomaly."
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hand), FadeIn(a30)], keep=[h, dial, q], rt=0.8)
            self.play(ang.animate.set_value(np.radians(750)), run_time=2.5, rate_func=smooth)
            self.at(t, T[1][0])
            self.play(FadeIn(back), run_time=1.0)
            with self.key_after(t, "Newton converges fast, but only from a start that is close enough to the root.",
                                cite="Vallado §2.2.5, pp. 63, 65; p. 74, Fig. 2-10") as t2:
                self.seq(t2, [(Indicate(hand, color=MC_, scale_factor=1.05), 1.2)])

    # ==================================================================
    # 4 · Hyperbolas
    # ==================================================================
    def ch_hyperbola(self):
        h = self.heading("4 · Hyperbolas")
        s = 0.55
        fc = np.array([-2.2, -0.3, 0])
        pp = 4.0
        ninf = np.radians(NU_MAX_H)
        nus = np.linspace(-ninf + 0.02, ninf - 0.02, 400)
        pts = [fc + s * np.array([pp / (1 + E_H * np.cos(v)) * np.cos(v), pp / (1 + E_H * np.cos(v)) * np.sin(v), 0])
               for v in nus]
        box = (CX0, SPLIT - GUTTER, CY0, CY1)
        hyp = VGroup(*[polyline(r, SC_, 5) for r in clip_runs(pts, box, 0.15)])
        for x in hyp:
            x.audit_ok = True
        ear = earth_disc(fc, 0.3)
        f1 = VGroup(MathTex(r"a < 0", font_size=MT),
                    MathTex(r"M = e\sinh H - H", font_size=MT, color=MC_),
                    MathTex(r"r = a\,(1 - e\cosh H)", font_size=MT, color=SC_)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to([RX, 0.9, 0])
        txt = ("A hyperbola has positive energy, so its semi-major axis is negative. The helper angle becomes the "
               "hyperbolic anomaly, H. Kepler's equation turns into M equals e times the hyperbolic sine of H, minus "
               "H. And the distance uses the hyperbolic cosine.")
        with self.S(txt, cite="Vallado §2.2.3, pp. 53, 55, 57, Eqs. (2-33), (2-38)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(ear), Create(hyp)], rt=1.2)
            self.play(FadeIn(f1[0]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(Write(f1[1]), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Write(f1[2]), run_time=1.2)

        notes = VGroup(Text("H measures an area, not an angle", font_size=TS),
                       Text("M: any real number", font_size=TS)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        notes.move_to([RX, -1.8, 0])
        if notes.width > RBOX[1] - RBOX[0] - 0.2:
            notes.scale_to_fit_width(RBOX[1] - RBOX[0] - 0.2)
            self.mark_small(notes)
        txt = ("H is not an angle. It measures an area. And the satellite never comes back, so M never wraps "
               "around. It can be any real number.")
        with self.S(txt, cite="Vallado §2.2.3, p. 54; p. 53, Fig. 2-4") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(notes[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(notes[1]), run_time=1.0)

        ax = Axes(x_range=[0, 4, 1], y_range=[0, 50, 10], x_length=6.6, y_length=4.4,
                  axis_config={"stroke_width": 4, "color": GREY_B, "include_ticks": True, "tick_size": 0.08},
                  tips=False).move_to([-2.6, -0.25, 0])
        cur = ax.plot(lambda x: E_H * np.sinh(x) - x, x_range=[0, 3.95], color=MC_, stroke_width=5)
        cur.audit_ok = True
        xl = VGroup(MathTex("H", font_size=MS, color=SC_).next_to(ax.c2p(4, 0), UR, buff=0.1),
                    MathTex("M", font_size=MS, color=MC_).next_to(ax.c2p(0, 50), RIGHT, buff=0.15),
                    MathTex("0", font_size=MS, color=GREY_B).next_to(ax.c2p(0, 0), DOWN, buff=0.15),
                    MathTex("4", font_size=MS, color=GREY_B).next_to(ax.c2p(4, 0), DOWN, buff=0.15))
        tag = MathTex(r"e = 2", font_size=MT, color=MC_).move_to([RX, 2.0, 0])
        qq = MathTex(r"M \times 2 \;\Rightarrow\; H \times 2\ ?", font_size=MT).move_to([RX, 0.8, 0])
        with self.S("Here is a question for you. M doubles. Does H double too?", tone="question") as t:
            self.swap([FadeIn(ax), FadeIn(xl), FadeIn(tag), FadeIn(qq)], keep=[h], rt=1.0)
            self.play(Create(cur), run_time=max(0.5, min(1.5, t.remaining - 0.2)))
        self.wait(QPAUSE)

        pts2 = VGroup()
        for Mv, Hv in ((10.0, H10), (20.0, H20)):
            pts2.add(DashedLine(ax.c2p(0, Mv), ax.c2p(Hv, Mv), color=GREY_B, stroke_width=4, dash_length=0.08),
                     DashedLine(ax.c2p(Hv, Mv), ax.c2p(Hv, 0), color=GREY_B, stroke_width=4, dash_length=0.08),
                     Dot(ax.c2p(Hv, Mv), radius=0.1, color=SC_))
        vals = VGroup(MathTex(rf"M = 10:\ H = {H10:.1f}", font_size=MT),
                      MathTex(rf"M = 20:\ H = {H20:.1f}", font_size=MT)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        vals.move_to([RX, -0.6, 0])
        txt = ("No. For e equal to two, an M of ten gives an H of two point five. An M of twenty gives only three "
               "point one. The hyperbolic sine grows exponentially, so H grows slowly.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(pts2[0:3]), FadeIn(vals[0])], keep=[h, ax, xl, tag, cur], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(pts2[3:6]), FadeIn(vals[1]), run_time=1.2)

        alg = Text("start values: §2.2.5", font_size=TS, color=GREY_B).move_to([RX + 0.6, -2.3, 0])
        if alg.width > RBOX[1] - RBOX[0] - 0.2:
            alg.scale_to_fit_width(RBOX[1] - RBOX[0] - 0.2)
            self.mark_small(alg)
        txt = ("Newton works here too, with its own start values. The book discusses them for both cases. Check "
               "that the first step does not overshoot.")
        with self.S(txt, cite="Vallado §2.2.5, p. 71, Algorithm 4; pp. 74–77") as t:
            self.seq(t, [(FadeIn(alg), 1.0)])
            with self.key_after(t, "Same recipe for the hyperbola, with hyperbolic functions. And H measures an area, "
                                   "not an angle.", cite="Vallado §2.2.3, pp. 54, 57, Eq. (2-38)") as t2:
                self.seq(t2, [(Indicate(cur, color=MC_, scale_factor=1.0), 1.2)])

    # ==================================================================
    # 5 · Propagation with f and g
    # ==================================================================
    def ch_fg(self):
        h = self.heading("5 · Propagation with f and g")
        earth, orb = self.orbit()
        tt = ValueTracker(0.0)

        def st():
            return state_at(T0_FG + tt.get_value())
        r0p, v0p = S0[0], S0[1]
        VS = 1.2 / np.linalg.norm(v0p)                       # scene length of v0 (independent of the km scale)

        r0a = arrow2(FOC, opt(r0p), WHITE, 6, 0.22)
        v0a = arrow2(opt(r0p), opt(r0p) + VS * np.array([*v0p, 0]) / 1.0 * 1.0, SC_, 6, 0.22)
        l_r0 = MathTex(r"\mathbf r_0", font_size=MS).next_to(opt(r0p), LEFT, buff=0.15)
        l_v0 = MathTex(r"\mathbf v_0", font_size=MS, color=SC_).next_to(v0a.get_end(), DOWN, buff=0.12)
        sat = always_redraw(lambda: Dot(opt(st()[0]), radius=0.13, color=SC_))
        q = VGroup(MathTex(r"\mathbf r_0,\ \mathbf v_0\ \text{now}", font_size=MT),
                   MathTex(r"\mathbf r,\ \mathbf v\ \text{after}\ \Delta t\ ?", font_size=MT, color=SC_)
                   ).arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to([RX, 1.5, 0])
        txt = ("Now the real job, called Kepler's problem. You know position and velocity now. Where is the satellite "
               "after a time delta t? The book calls the answer the basis of virtually all planning and operational "
               "simulations.")
        with self.S(txt, cite="Vallado §2.3, p. 79") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(earth), FadeIn(orb), FadeIn(sat)], rt=1.0)
            self.play(GrowArrow(r0a), FadeIn(l_r0), GrowArrow(v0a), FadeIn(l_v0), FadeIn(q[0]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(q[1]), run_time=1.0)

        def comb():
            r1 = st()[0]
            f_, g_, _, _ = fg(S0, st())
            a_ = opt(f_ * r0p)
            g1 = arrow2(FOC, a_, WHITE, 5, 0.2, opacity=0.8)
            g2 = arrow2(a_, opt(f_ * r0p + g_ * v0p), SC_, 5, 0.2, opacity=0.8)
            rr = arrow2(FOC, opt(r1), EC_, 7, 0.24)
            return VGroup(g1, g2, rr)
        cmb = always_redraw(comb)
        eq = VGroup(MathTex(r"\mathbf r = f\,\mathbf r_0 + g\,\mathbf v_0", font_size=MT, color=EC_),
                    MathTex(r"\mathbf v = \dot f\,\mathbf r_0 + \dot g\,\mathbf v_0", font_size=MT)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to([RX, 1.5, 0])
        txt = ("The orbit is flat, so every later position lies in the plane of r zero and v zero. So r is f times "
               "r zero, plus g times v zero. The velocity uses f dot and g dot the same way. f and g are just "
               "numbers, the f and g functions.")
        with self.S(txt, cite="Vallado §2.3.1, pp. 82–83, Eq. (2-58)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(eq[0])], keep=[h, earth, orb, sat, r0a, v0a, l_r0, l_v0], rt=1.0)
            self.add(cmb)
            self.play(tt.animate.set_value(2 * 3600.0), run_time=2.5)
            self.at(t, T[2][0])
            self.play(FadeIn(eq[1]), run_time=1.0)
            self.play(tt.animate.set_value(4 * 3600.0), run_time=max(1.0, t.remaining - 0.4))

        forms = VGroup(MathTex(r"f = 1 - \frac{r}{p}\,(1 - \cos\Delta\nu)", font_size=MS),
                       MathTex(r"g = \frac{r\,r_0 \sin\Delta\nu}{\sqrt{\mu p}}", font_size=MS),
                       MathTex(r"\dot g = 1 - \frac{r_0}{p}\,(1 - \cos\Delta\nu)", font_size=MS)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([RX, -1.2, 0])
        if forms.width > RBOX[1] - RBOX[0] - 0.2:
            forms.scale_to_fit_width(RBOX[1] - RBOX[0] - 0.2)
            self.mark_small(forms)
        txt = ("With the change in true anomaly, delta nu, they have closed forms. Here are f, g and g dot.")
        with self.S(txt, cite="Vallado §2.3.1, p. 84, Eq. (2-64)") as t:
            self.seq(t, [(Write(forms), 2.0)])

        ident = MathTex(r"f\dot g - \dot f g = 1", font_size=MT, color=GREEN).move_to([RX, -0.1, 0])
        box = SurroundingRectangle(ident, color=GREEN, buff=0.15, stroke_width=5)
        txt = ("Angular momentum is constant. That forces f times g dot, minus f dot times g, to equal one. It fixes "
               "f dot, and it is a free check for your code.")
        with self.S(txt, cite="Vallado §2.3.1, pp. 83–84, Eq. (2-63)") as t:
            self.swap([FadeIn(ident)], keep=[h, earth, orb, sat, r0a, v0a, l_r0, l_v0, cmb, eq], rt=1.0)
            self.seq(t, [(Create(box), 1.0)])

        def readout():
            f_, g_, fd_, gd_ = fg(S0, st())
            return VGroup(MathTex(rf"f = {sgn(f_, 2)}", font_size=MS),
                          MathTex(rf"g = {sgn(g_ / 3600, 2)}\ \mathrm{{h}}", font_size=MS),
                          MathTex(rf"f\dot g - \dot f g = {f_ * gd_ - fd_ * g_:.6f}", font_size=MS, color=GREEN)
                          ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([RX, -1.9, 0])
        live = always_redraw(readout)
        for _t in np.linspace(0, DT_FG, 25):                     # the live check shows 1.000000 throughout
            _f, _g, _fd, _gd = fg(S0, state_at(T0_FG + _t + 1e-3))
            assert f"{_f * _gd - _fd * _g:.6f}" == "1.000000"
        txt = ("Let's run it on the Molniya orbit, for six hours. As the satellite moves, f and g change, and the "
               "check stays at one.")
        with self.S(txt) as t:
            self.swap([FadeIn(live)], keep=[h, earth, orb, sat, r0a, v0a, l_r0, l_v0, cmb, eq, ident, box], rt=1.0)
            self.play(tt.animate.set_value(0.0), run_time=1.0)
            self.play(tt.animate.set_value(DT_FG), run_time=max(2.0, t.remaining - 0.4), rate_func=linear)

        steps = VGroup(Text("1 · state → a, e, anomaly", font_size=TX),
                       Tex(r"2 $\,\cdot\,$ $M = M_0 + n\,\Delta t$", font_size=MS),
                       Text("3 · solve Kepler's equation", font_size=TX),
                       Text("4 · f, g → new state", font_size=TX)).arrange(DOWN, aligned_edge=LEFT, buff=0.4)
        steps.move_to(center_of(CBOX))
        txt = ("Every propagator has four steps. From the state, get a, e, and the anomaly. Advance M by n times "
               "delta t. Solve Kepler's equation. Then build f and g, and the new state.")
        with self.S(txt, cite="Vallado §2.3.1, pp. 80–81, Algorithm 7") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(steps[0])], keep=[h], rt=1.0)
            for k in range(1, 4):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(steps[k], shift=0.2 * RIGHT), run_time=0.9)

        d7 = Text("f in terms of E: derivation D7", font_size=TX, color=GREY_B).next_to(steps, DOWN, buff=0.5)
        txt = ("You need only a, e and the anomaly, not the full element set. In terms of E, f and g need no p and no "
               "nu. The formula for f is yours to derive, in derivation D seven.")
        with self.S(txt, cite="Vallado §2.3.1, p. 85, Eq. (2-65)") as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(steps[0], color=YELLOW, scale_factor=1.05), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(d7), run_time=1.0)

        # quick check: round trip
        q1 = MathTex(r"+\Delta t,\ \text{then}\ -\Delta t", font_size=MT).move_to([RX, 1.6, 0])
        q2 = MathTex(r"\text{land where?}", font_size=MT, color=SC_).move_to([RX, 0.5, 0])
        txt = "Time for a quick check. Propagate forward by delta t, then back by delta t. Where must you land?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(earth), FadeIn(orb), FadeIn(q1), FadeIn(q2)], keep=[h], rt=1.0)
        self.wait(QPAUSE)

        p0 = Dot(opt(S0[0]), radius=0.16, color=WHITE)
        p1 = Dot(opt(R1), radius=0.13, color=SC_)
        go = CurvedArrow(opt(S0[0]) + np.array([0.25, 0.1, 0]), opt(R1) + np.array([0.1, 0.25, 0]), color=SC_,
                         stroke_width=5, angle=-TAU / 6)
        back = CurvedArrow(opt(R1) + np.array([-0.1, -0.25, 0]), opt(S0[0]) + np.array([0.1, -0.3, 0]), color=GREEN,
                           stroke_width=5, angle=-TAU / 6)
        for m in (go, back):
            m.audit_ok = True
        res = VGroup(MathTex(r"\text{start again}", font_size=MT, color=GREEN),
                     MathTex(rf"|\Delta \mathbf r| < 10^{{{ROUND_EXP}}}\ \mathrm{{m}}", font_size=MT, color=GREEN)
                     ).arrange(DOWN, buff=0.3).move_to([RX, -1.2, 0])
        txt = ("Exactly at the start. Let's run it with f and g. Six hours out, and six hours back. The difference is "
               "far below a millimeter.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(p0), FadeIn(res[0]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(Create(go), FadeIn(p1), run_time=1.0)
            self.play(Create(back), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(res[1]), run_time=1.0)
            with self.key_after(t, "r is f r zero plus g v zero. Check f g dot minus f dot g, and the round trip.",
                                cite="Vallado §2.3.1, pp. 83–84, Eqs. (2-58), (2-63)") as t2:
                self.seq(t2, [(Indicate(res[1], color=GREEN, scale_factor=1.08), 1.2)])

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
                self.mark_small(mob)
            return mob.move_to([x0 + cw / 2, y0 + 0.4, 0])

        s = 0.95 / A
        # 1: the clock (M) and the satellite
        c = mid(0)
        f0 = c + np.array([A * E * s, 0, 0])
        ell = smooth_curve([f0 + s * np.array([*xy_of_E(x), 0]) for x in np.linspace(0, 2 * np.pi, 121)], GREY_B, 4)
        cir = Circle(radius=A * s, color=MC_, stroke_width=4).move_to(c)
        cir.audit_ok = True
        g = VGroup(cir, ell, Line(c, c + A * s * np.array([0, 1, 0]), color=MC_, stroke_width=5),
                   Dot(f0 + s * np.array([*xy_of_E(E_Q), 0]), radius=0.1, color=SC_))
        out.append(VGroup(g, cap(0, Text("M: a steady clock", font_size=TS))))
        # 2: helper circle and E
        c = mid(1)
        f1 = c + np.array([A * E * s, 0, 0])
        ell = smooth_curve([f1 + s * np.array([*xy_of_E(x), 0]) for x in np.linspace(0, 2 * np.pi, 121)], GREY_B, 4)
        cir = Circle(radius=A * s, color=EC_, stroke_width=4).move_to(c)
        cir.audit_ok = True
        sp = f1 + s * np.array([*xy_of_E(E_DEMO), 0])
        cp = c + A * s * np.array([np.cos(E_DEMO), np.sin(E_DEMO), 0])
        g = VGroup(cir, ell, Line(c, cp, color=EC_, stroke_width=5), DashedLine(sp, cp, color=WHITE, stroke_width=4),
                   Dot(sp, radius=0.1, color=SC_))
        out.append(VGroup(g, cap(1, MathTex(r"M = E - e\sin E", font_size=MS, color=MC_))))
        # 3: flat tangent
        c = mid(2)
        x0, x1 = c[0] - 1.5, c[0] + 1.5
        base = c[1] - 0.6
        Ft, dFt = F_of(E_TRAP, M_TRAP)
        ky = 1.5 / Ft(2 * np.pi)
        crv = smooth_curve([[x0 + 3 * u, base + ky * Ft(2 * np.pi * u), 0] for u in np.linspace(0, 1, 60)], FC_, 4)
        xe1 = x0 + 3 * TRAP[1] / (2 * np.pi)
        g = VGroup(Line([x0, base, 0], [x1, base, 0], color=GREY_B, stroke_width=4), crv,
                   Line([x0 + 3 * M_TRAP / (2 * np.pi), base + ky * Ft(M_TRAP), 0], [xe1, base, 0], color=YELLOW,
                        stroke_width=5))
        g[2].audit_ok = True
        out.append(VGroup(g, cap(2, MathTex(r"F'(0) = 1 - e", font_size=MS, color=FC_))))
        # 4: hyperbola
        c = mid(3)
        fcen = c + np.array([0.4, 0, 0])
        nn = np.radians(NU_MAX_H)
        hp = [fcen + 0.35 * np.array([1.6 / (1 + 2 * np.cos(v)) * np.cos(v), 1.6 / (1 + 2 * np.cos(v)) * np.sin(v), 0])
              for v in np.linspace(-nn + 0.05, nn - 0.05, 300)]
        bx = (c[0] - 1.9, c[0] + 1.9, c[1] - 0.95, c[1] + 0.95)
        g = VGroup(earth_disc(fcen, 0.18), *[polyline(r, SC_, 4) for r in clip_runs(hp, bx, 0.0)])
        for x in g[1:]:
            x.audit_ok = True
        out.append(VGroup(g, cap(3, MathTex(r"M = e\sinh H - H", font_size=MS, color=MC_))))
        # 5: f r0 + g v0
        c = mid(4)
        o = c + np.array([-1.2, -0.7, 0])
        a1 = o + np.array([1.4, 0.2, 0])
        a2 = a1 + np.array([0.6, 1.1, 0])
        g = VGroup(arrow2(o, a1, WHITE, 5, 0.18), arrow2(a1, a2, SC_, 5, 0.18), arrow2(o, a2, EC_, 6, 0.2))
        out.append(VGroup(g, cap(4, MathTex(r"\mathbf r = f\,\mathbf r_0 + g\,\mathbf v_0", font_size=MS, color=EC_))))
        return out

    def ch_recap(self):
        h = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(h)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("M is a clock that grows evenly with time. Kepler's equation links it to E, and E gives the position.")
        with self.S(txt, cite="Vallado §2.2, pp. 45–48, Eqs. (2-4) to (2-6), (2-8), (2-11)", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][1], color=MC_, scale_factor=1.1), run_time=0.9)
            self.at(t, max(0.0, T[1][0] - 0.3))
            self.play(FadeIn(th[1], scale=0.9), run_time=0.9)
        txt = ("Newton finds E fast, from a safe start. Hyperbolas follow the same recipe, with hyperbolic functions.")
        with self.S(txt, cite="Vallado §2.2.5, pp. 63–65, 74; §2.2.3, p. 57, Eq. (2-38)", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(FadeIn(th[2], scale=0.9), run_time=0.9)
            self.at(t, max(0.0, T[1][0] - 0.3))
            self.play(FadeIn(th[3], scale=0.9), run_time=0.9)
        txt = "And f and g carry r zero and v zero forward, with a built in check."
        with self.S(txt, cite="Vallado §2.3.1, pp. 83–84, Eqs. (2-58), (2-63)", tone="key") as t:
            self.seq(t, [(FadeIn(th[4], scale=0.9), 0.9)])

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=SC_),
                     Text("D5, D6, D7  ·  gnclab check m03.L3", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.45).move_to(center_of(CBOX))
        with self.S("Next, open the lesson notebook. Build your solver and your propagator, and run the lesson check. "
                    "Then derive D five to D seven on paper.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
