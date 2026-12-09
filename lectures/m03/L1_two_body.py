"""m03.L1 - The two-body problem (animated lecture).

Built on the approved M01 lectures and M02 L1-L4 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01 and M02):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy from the same values the
  narration uses (asserted below): the example orbit is integrated numerically,
  and its invariants, areas, speeds and period are real computations;
- after every animation a layout check reports content outside the grid,
  text below the phone minimum sizes and lines thinner than 4.

Examiner rule: this lecture does not show or say the vis-viva equation (derivation D1:
it says only that the two energy formulas combine into it), the magnitude of e in terms
of mu, the energy and h (derivation D2), the proof that de/dt = 0 (lesson exercise), the
semi-major axis from r and v as one formula, e from the apsis radii, the hyperbolic
excess speed (drills), and it does not answer the lesson's check-yourself questions
(no comparison of two orbits with the same a; only a constant energy offset is shown,
not a drifting one). It does not show the energy-error plot of the notebook (the learner
predicts its shape first). It names D1, D2 and the notebook instead.

Course conventions (lesson m03 L1; Vallado writes xi for the energy and a script P for
the period): r'' = -mu r / r^3, h = r x v, eps = v^2/2 - mu/r, e = (v x h)/mu - r/r,
r = p / (1 + e cos nu), p = h^2/mu, eps = -mu/(2a), T = 2 pi sqrt(a^3/mu). SI units, mu and
R_E as in the lesson (Vallado p. 31). Every cited narration block is listed in
L1_two_body.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy.integrate import solve_ivp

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


RC = WHITE                        # position r
VC = YELLOW                       # velocity v
HC = "#58c4dd"                    # angular momentum h (the course's BLUE accent)
EC = GREEN                        # eccentricity vector e
GC = RED                          # gravity, potential energy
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
# math (numpy only)
# ----------------------------------------------------------------------------
MU = 3.986004418e14               # m^3/s^2 (Vallado §1.3.5, p. 31: 3.986004418e5 km^3/s^2)
R_E = 6378137.0                   # m (Vallado p. 31: 6378.137 km)


def two_body(t, x):
    """Vallado Eq. (1-14) as six first-order equations (§8.4, p. 526)."""
    r = x[:3]
    return np.r_[x[3:], -MU * r / np.linalg.norm(r) ** 3]


def invariants(x):
    r, v = x[:3], x[3:]
    h = np.cross(r, v)                                       # Eq. (1-15)
    eps = v @ v / 2 - MU / np.linalg.norm(r)                 # Eq. (1-20), c = 0
    e = np.cross(v, h) / MU - r / np.linalg.norm(r)          # Vallado p. 97 (Eq. 1-23 / mu)
    return h, eps, e


def conic_xy(p, e, nus):
    """Eq. (1-24): r = p / (1 + e cos nu), periapsis along +x, focus at the origin (km in, km out)."""
    r = p / (1 + e * np.cos(nus))
    return np.c_[r * np.cos(nus), r * np.sin(nus)]


# intro: two real orbits (Vallado §9.10, p. 726, Table 9-4: perigee / apogee altitudes, e)
ISS = (392.0, 406.0)
MOL = (1794.0, 38567.0)


def from_alts(zp, za):
    rp, ra = R_E / 1e3 + zp, R_E / 1e3 + za
    return (rp + ra) / 2, (ra - rp) / (ra + rp)             # a (km), e (from Eq. 2-75)


A_ISS, E_ISS = from_alts(*ISS)
A_MOL, E_MOL = from_alts(*MOL)
assert abs(E_ISS - 0.001033) < 5e-6 and abs(E_MOL - 0.692298) < 5e-6   # matches the table's e
assert f"{E_ISS:.3f}" == "0.001" and f"{E_MOL:.2f}" == "0.69"

# chapter 1: gravity at the surface and at 400 km
G_SURF = MU / R_E ** 2
G_400 = MU / (R_E + 400e3) ** 2
assert f"{G_SURF:.1f}" == "9.8" and f"{G_400:.1f}" == "8.7"
assert round(100 * G_400 / G_SURF) == 89                                  # "almost ninety percent"

# the example orbit: 7000 km from the centre, 9.4 km/s, perpendicular to r (periapsis)
R0, V0 = 7000e3, 9.4e3
X0 = np.array([R0, 0.0, 0.0, 0.0, V0, 0.0])
H_VEC, EPS, E_VEC = invariants(X0)
H = np.linalg.norm(H_VEC)
E = np.linalg.norm(E_VEC)
A = -MU / (2 * EPS)                                                       # Eq. (1-21)
P = H ** 2 / MU                                                           # Eq. (1-19)
RP, RA = A * (1 - E), A * (1 + E)                                         # Eq. (2-75)
VA = H / RA                                                               # Eq. (1-17)
T_ORB = 2 * np.pi * np.sqrt(A ** 3 / MU)                                  # Eq. (1-26)
V_C = np.sqrt(MU / R0)                                                    # Eq. (1-33)
V_ESC = np.sqrt(2 * MU / R0)                                              # Eq. (1-34)
assert np.isclose(P, A * (1 - E ** 2)) and np.isclose(RP, R0)            # Eq. (1-19); start = periapsis
assert np.allclose(E_VEC / E, [1, 0, 0])                                  # e points to periapsis (start point)
assert f"{H / 1e6:,.0f}" == "65,800"
assert f"{V0 ** 2 / 2 / 1e6:.1f}" == "44.2" and f"{MU / R0 / 1e6:.1f}" == "56.9" and f"{EPS / 1e6:.1f}" == "-12.8"
assert round(V0 ** 2 / 2 / 1e6) == 44 and round(MU / R0 / 1e6) == 57 and round(EPS / 1e6) == -13
assert f"{A / 1e3:,.0f}" == "15,616" and 15550e3 < A < 15650e3                # "about fifteen thousand six hundred"
assert f"{E:.2f}" == "0.55"
assert f"{VA / 1e3:.1f}" == "2.7"
assert f"{V_C / 1e3:.2f}" == "7.55" and f"{V_ESC / 1e3:.2f}" == "10.67"
assert f"{T_ORB / 60:.0f}" == "324"
assert V_C < V0 < V_ESC

# the orbit, integrated (scene motion and checks)
SOL = solve_ivp(two_body, (0, T_ORB), X0, method="DOP853", rtol=1e-12, atol=1e-6, dense_output=True)
assert np.linalg.norm(SOL.y[:3, -1] - X0[:3]) < 10.0                     # closes after one period (m)


def state(t):
    return SOL.sol(float(t) % T_ORB)


for _t in np.linspace(0, T_ORB, 37):
    _h, _eps, _e = invariants(state(_t))
    assert np.allclose(_h, H_VEC, rtol=1e-9) and abs(_eps / EPS - 1) < 1e-9 and np.allclose(_e, E_VEC, atol=1e-8)
assert abs(np.linalg.norm(state(T_ORB / 2)[:3]) / RA - 1) < 1e-8                 # apoapsis after half a period
assert abs(np.linalg.norm(state(T_ORB / 2)[3:]) / VA - 1) < 1e-8

# equal areas in equal times (8 slices of one period)
N_WEDGE = 8


def wedge_pts(k, n=60):
    ts = np.linspace(k * T_ORB / N_WEDGE, (k + 1) * T_ORB / N_WEDGE, n)
    return np.array([[0.0, 0.0]] + [state(t)[:2] for t in ts])


def shoelace(P2):
    x, y = P2[:, 0], P2[:, 1]
    return 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


_areas = np.array([shoelace(wedge_pts(k, 400)) for k in range(N_WEDGE)])
assert np.max(np.abs(_areas / _areas.mean() - 1)) < 2e-3
assert abs(_areas.sum() / (np.pi * A * A * np.sqrt(1 - E ** 2)) - 1) < 2e-3   # the slices fill the ellipse

# chapter 3: Kepler's third law for the station (Table 9-4) and doubling a
T_ISS = 2 * np.pi * np.sqrt((A_ISS * 1e3) ** 3 / MU) / 60
T_ISS_TABLE = 1440.0 / 15.560843
assert f"{T_ISS:.1f}" == "92.5" and f"{T_ISS_TABLE:.1f}" == "92.5"
assert f"{A_ISS:,.0f}" == "6,777"
K_DOUBLE = 2 ** 1.5
assert f"{K_DOUBLE:.2f}" == "2.83" and round(K_DOUBLE, 1) == 2.8

# chapter 4: the conic family at 7000 km


def family(v):
    """Shape at r0 = 7000 km for a speed v perpendicular to r (computed from the invariants)."""
    h, eps, e = invariants(np.array([R0, 0, 0, 0, v, 0]))
    return np.linalg.norm(h) ** 2 / MU, np.linalg.norm(e), eps


V_FAST = 11.5e3
for _v, _name in ((V_C, "circle"), (V0, "ellipse"), (V_ESC, "parabola"), (V_FAST, "hyperbola")):
    _p, _e, _eps = family(_v)
    assert {"circle": abs(_e) < 1e-9, "ellipse": 0 < _e < 1 and _eps < 0,
            "parabola": abs(_e - 1) < 1e-9 and abs(_eps) < 1e-3, "hyperbola": _e > 1 and _eps > 0}[_name]
assert -MU / (2 * family(V_FAST)[2]) < 0                                  # a < 0 for the hyperbola

# chapter 5: a constant energy error of one (two) part(s) in a million
DELTA = 1e-6


def late(delta, n_orbits):
    a2 = -MU / (2 * EPS * (1 - delta))                                     # energy higher by delta * |eps|
    t2 = 2 * np.pi * np.sqrt(a2 ** 3 / MU)
    return a2 / A - 1, t2 / T_ORB - 1, n_orbits * (t2 - T_ORB)


DA, DT, LATE1 = late(DELTA, 1000)
_, _, LATE2 = late(2 * DELTA, 1000)
assert abs(DA / DELTA - 1) < 1e-4 and abs(DT / (1.5 * DELTA) - 1) < 1e-4
assert f"{DT * T_ORB:.3f}" == "0.029" and round(100 * DT * T_ORB) == 3       # "three hundredths of a second"
assert f"{LATE1:.0f}" == "29" and 25 < LATE1 < 35                          # "about half a minute"
assert f"{LATE2:.0f}" == "58" and 55 < LATE2 < 65                          # "about one minute"


# ----------------------------------------------------------------------------
# number formats and helpers
# ----------------------------------------------------------------------------

def sgn(x, d):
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


def earth_disc(c, r, edge=HC):
    d = Circle(radius=r, color=edge, stroke_width=4, fill_color=EARTH, fill_opacity=1).move_to(c)
    d.audit_ok = True
    return d


def hsym(c, r=0.2, color=HC):
    """Vector out of the screen."""
    return VGroup(Circle(r, color=color, stroke_width=5).move_to(c), Dot(c, radius=0.07, color=color))


def clip_runs(pts, box, pad=0.06):
    """Pieces of a polyline that stay inside the box (for open conics)."""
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


# screen map of the example orbit (chapters 2-5): ellipse centre OC, Earth at the focus
S_ORB = 2.75 / (A / 1e3)                         # scene units per km
OC = np.array([LX + 0.1, -0.35, 0.0])
FOC = OC + np.array([A / 1e3 * E * S_ORB, 0, 0])
R_EARTH_S = R_E / 1e3 * S_ORB


def orb_pt(xy_m):
    return FOC + np.array([xy_m[0] / 1e3 * S_ORB, xy_m[1] / 1e3 * S_ORB, 0.0])


V_SCALE = 0.15                                   # scene units per km/s


class Lecture(LectureScene):
    lecture_id = "m03.L1"
    title = "The two-body problem"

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
        self.ch_model()
        self.ch_h()
        self.ch_energy()
        self.ch_ecc()
        self.ch_check()
        self.ch_recap()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def orbit_picture(self):
        """The example orbit, to scale: Earth at the focus, the ellipse, and a scale note."""
        earth = earth_disc(FOC, R_EARTH_S)
        pts = [orb_pt(state(t)[:2]) for t in np.linspace(0, T_ORB, 241)]
        orb = smooth_curve(pts, GREY_B, 5)
        return earth, orb

    def sat_group(self, tt, show_r=True, show_v=True, show_e=False):
        """Satellite at orbit time tt (a ValueTracker), with live r, v (and e) arrows."""
        def build():
            x = state(tt.get_value())
            p = orb_pt(x[:2])
            g = VGroup()
            if show_e:
                _, _, ev = invariants(x)
                g.add(arrow2(FOC, FOC + np.array([ev[0], ev[1], 0]) * 2.4, EC, 7, 0.24))
            if show_r:
                g.add(arrow2(FOC, p, RC, 6, 0.22))
            if show_v:
                g.add(arrow2(p, p + V_SCALE * np.array([x[3], x[4], 0]) / 1e3, VC, 6, 0.22))
            g.add(Dot(p, radius=0.11, color=WHITE))
            for m in g:
                m.audit_ok = True
            return g
        return always_redraw(build)

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 3 · about 9 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.mark_small(card[0])

        # two real orbits to scale (Vallado Table 9-4)
        s = 4.4 / (2 * A_MOL * np.sqrt(1 - E_MOL ** 2))
        ec = np.array([0.0, -0.75, 0])
        earth = earth_disc(ec, R_E / 1e3 * s, edge=EARTH)      # no outline: the ISS ring stays visible
        nus = np.linspace(-np.pi, np.pi, 361)
        mol = conic_xy(A_MOL * (1 - E_MOL ** 2), E_MOL, nus)
        mol_c = smooth_curve([ec + s * np.array([-x, y, 0]) for x, y in mol], YELLOW, 5)    # periapsis to the left
        iss = conic_xy(A_ISS * (1 - E_ISS ** 2), E_ISS, nus)
        iss_c = smooth_curve([ec + s * np.array([x, y, 0]) for x, y in iss], HC, 5)
        assert mol_c.get_right()[0] < CX1 - 0.2 and mol_c.get_top()[1] < CY1 and mol_c.get_bottom()[1] > CY0
        l_iss = VGroup(Text("ISS", font_size=TS, color=HC),
                       MathTex(r"392\text{--}406\ \mathrm{km},\ e = 0.001", font_size=MS, color=HC)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([-4.2, -1.0, 0])
        l_mol = VGroup(Text("Molniya 1-93", font_size=TS, color=YELLOW),
                       MathTex(r"1794\text{--}38\,567\ \mathrm{km},\ e = 0.69", font_size=MS, color=YELLOW)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([3.9, 2.15, 0])
        if l_mol.width > 5.2:
            l_mol.scale_to_fit_width(5.2)
            self.mark_small(l_mol)
        pin = arrow2(l_iss.get_right() + 0.1 * RIGHT, ec + (R_E / 1e3 * s + 0.08) * np.array([-0.8, -0.6, 0]),
                     HC, 5, 0.18)
        src = Text("data: Vallado, Table 9-4", font_size=TS, color=GREY_B).move_to([-3.8, -2.55, 0])
        txt = ("Welcome to Module three. Here are two real orbits from a table in the course textbook on orbits. The International "
               "Space Station flies on an almost perfect circle, about four hundred kilometers up. A Molniya "
               "satellite swings from below two thousand kilometers to almost thirty nine thousand.")
        with self.S(txt, cite="Vallado §9.10, pp. 724, 726, Table 9-4") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeOut(card), FadeIn(earth), FadeIn(src), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Create(iss_c), FadeIn(l_iss), GrowArrow(pin), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Create(mol_c), FadeIn(l_mol), run_time=2.0)

        one = MathTex(r"\ddot{\mathbf r} = -\frac{\mu}{r^3}\,\mathbf r", font_size=MT).move_to([-4.2, 1.6, 0])
        one.audit_ok = True
        txt = ("Very different shapes, yet one equation describes both. It is the two body problem, often the "
               "starting point for more complex study. Perturbations change real orbits, and the station needs many maneuvers "
               "to keep its orbit. Today, you study the ideal case.")
        with self.S(txt, cite="Vallado §1.3, pp. 20, 23, Eq. (1-14); §9.10, p. 724") as t:
            T = self.sent_times(t, txt)
            self.play(Write(one), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Indicate(iss_c, color=WHITE, scale_factor=1.05), run_time=1.5)

        # where we are ------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module three, lesson one. Next come orbital elements, Kepler's equation, and Earth frames. "
               "In Module four, you add perturbations to today's equation.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[0], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Circumscribe(mods[3], color=YELLOW, stroke_width=5, buff=0.1), run_time=1.6)

        # recap of M02 L4 ---------------------------------------------------
        h_back = band_title("From Module 2, lesson 4")
        th = self.m02l4_thumbs()
        txt = ("A quick look back at the last lesson. Runge Kutta four gives every stage its own time and its own "
               "state. Halve a small step, and the error drops about sixteen fold. And the drift of a quantity that "
               "should stay constant is a free health check.")
        with self.S(txt, cite="Vallado §8.5, p. 529, Eq. (8-6); M&C §3.3.1, p. 79, Eq. (3.58)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ write the two-body equation and integrate it", font_size=MS),
            Tex(r"2 $\,\cdot\,$ compute its three constants: $\mathbf h$, $\varepsilon$, $\mathbf e$", font_size=MS),
            Tex(r"3 $\,\cdot\,$ find shape, size and period: conic, energy, Kepler III", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        if goals.width > CX1 - CX0 - 0.3:
            goals.scale_to_fit_width(CX1 - CX0 - 0.3)
            self.mark_small(goals)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, write the two body equation and integrate it. Second, "
               "compute its three constants of motion. Third, find the shape, the size, and the period of an "
               "orbit.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["One equation of motion", "Angular momentum: a flat orbit", "Energy sets the size",
                        "The eccentricity vector and the conic", "Check your propagator", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def m02l4_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            x0 = CX0 + cw * i
            if mob.width > cw - 0.25:
                mob.scale_to_fit_width(cw - 0.25)
                self.mark_small(mob)
            return mob.move_to([x0 + cw / 2, -2.2, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.5, 0])
        # 1: four stages
        c = mid(0)
        g = VGroup(Line(c + np.array([-1.5, -0.8, 0]), c + np.array([1.5, -0.8, 0]), color=GREY_B, stroke_width=4))
        for x, y in ((-1.2, -0.2), (0.0, 0.5), (0.0, -0.05), (1.2, 0.8)):
            g.add(Dot(c + np.array([x, y, 0]), radius=0.12, color=YELLOW))
        out.append(VGroup(g, cap(0, Text("stage time, stage state", font_size=TS))))
        # 2: error / 16 per halving
        c = mid(1)
        base = c[1] - 1.0
        b1 = Rectangle(width=0.9, height=2.2, stroke_width=0, fill_color=RED, fill_opacity=0.85)
        b1.move_to([c[0] - 0.8, base + 1.1, 0])
        b2 = Rectangle(width=0.9, height=2.2 / 16, stroke_width=0, fill_color=RED, fill_opacity=0.85)
        b2.move_to([c[0] + 0.8, base + 1.1 / 16, 0])
        g = VGroup(Line([c[0] - 1.6, base, 0], [c[0] + 1.6, base, 0], color=GREY_B, stroke_width=4), b1, b2)
        out.append(VGroup(g, cap(1, VGroup(Text("small step:", font_size=TS),
                                            MathTex(r"\Delta t/2 \to \text{error} \div 16", font_size=MS)
                                            ).arrange(DOWN, buff=0.15))))
        # 3: drift line
        c = mid(2)
        g = VGroup(Line(c + np.array([-1.3, -1.0, 0]), c + np.array([1.3, -1.0, 0]), color=GREY_B, stroke_width=4),
                   Line(c + np.array([-1.3, -1.0, 0]), c + np.array([-1.3, 1.0, 0]), color=GREY_B, stroke_width=4),
                   polyline([c + np.array([-1.1, -0.8, 0]), c + np.array([1.1, 0.7, 0])], HC, 6))
        out.append(VGroup(g, cap(2, Text("drift: a free health check", font_size=TS))))
        return out

    # ==================================================================
    # 1 · One equation of motion
    # ==================================================================
    def ch_model(self):
        h = self.heading("1 · One equation of motion")
        ec = np.array([-4.7, -1.0, 0])
        earth = earth_disc(ec, 1.0)
        elab = Text("Earth", font_size=TS).move_to(ec + 0.4 * DOWN)
        sp = ec + 2.9 * np.array([np.cos(np.radians(50)), np.sin(np.radians(50)), 0])
        sat = Dot(sp, radius=0.13, color=WHITE)
        rv = arrow2(ec, sp, RC, 6, 0.24)
        rv.audit_ok = True
        rl = MathTex(r"\mathbf r", font_size=MS, color=RC).move_to((ec + sp) / 2 + np.array([-0.45, 0.3, 0]))
        u = (ec - sp) / np.linalg.norm(ec - sp)
        pr = np.array([-u[1], u[0], 0])                    # perpendicular to r, away from the r label
        if pr[0] < 0:
            pr = -pr
        gv = arrow2(sp + 0.2 * u + 0.28 * pr, sp + 1.2 * u + 0.28 * pr, GC, 7, 0.24)
        gl = MathTex(r"\ddot{\mathbf r}", font_size=MS, color=GC).move_to(sp + 0.7 * u + 0.8 * pr)
        eq = MathTex(r"\ddot{\mathbf r}", r"= -\frac{\mu}{r^3}\,", r"\mathbf r", font_size=60).move_to([RX, 1.6, 0])
        eq[0].set_color(GC)
        txt = ("Picture two point masses, the Earth and your satellite. Gravity pulls them toward each other. Write r "
               "for the satellite's position, measured from the Earth's center. Then its relative motion obeys one "
               "equation. The acceleration is minus mu, times r, over r cubed.")
        with self.S(txt, cite="Vallado §1.3, pp. 21–23, Eqs. (1-12)–(1-14)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(earth), FadeIn(elab), FadeIn(sat)], rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(gv), FadeIn(gl), run_time=1.2)
            self.at(t, T[2][0])
            self.play(GrowArrow(rv), FadeIn(rl), run_time=1.2)
            self.at(t, T[4][0])
            self.play(Write(eq), run_time=2.0)

        mu1 = MathTex(r"\mu = G\,(m_\oplus + m_\text{sat}) \approx G\,m_\oplus", font_size=MS).move_to([RX, 0.0, 0])
        mu2 = MathTex(r"\mu = 3.986004418\times 10^{14}\ \mathrm{m^3/s^2}", font_size=MS).move_to([RX, -1.3, 0])
        txt = ("Mu is G times the sum of the two masses. The satellite is tiny, so mu is simply the Earth's "
               "gravitational parameter. In this course, it is about three point nine eight six times ten to the "
               "fourteen, in meters cubed per second squared.")
        with self.S(txt, cite="Vallado §1.3, p. 23, Eq. (1-13); §1.3.5, p. 31, Eq. (1-28), Example 1-1") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(mu1), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(mu2), run_time=1.2)

        # weakens with the square of the distance
        sats = VGroup()
        for d, ang in ((2.3, 70.0), (2.8, 35.0), (3.2, 5.0)):
            q = ec + d * np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang)), 0])
            w = (ec - q) / d
            L = 0.9 * (2.3 / d) ** 2                  # length ~ 1/d^2
            assert d - 0.15 - L > 1.0 + 0.2 and L > 0.45   # tip stays off the Earth disc; far arrow visible
            sats.add(VGroup(Dot(q, radius=0.12, color=WHITE), arrow2(q + 0.15 * w, q + (0.15 + L) * w, GC, 7, 0.2)))
        inv = MathTex(r"|\ddot{\mathbf r}| = \frac{\mu}{r^2}", font_size=MT, color=GC).move_to([RX, -0.2, 0])
        txt = "In plain words, the acceleration always points at the Earth's center. And it weakens with the square of the distance."
        with self.S(txt, cite="Vallado §1.3, pp. 21–23, Eq. (1-14)", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.swap([FadeIn(inv)], keep=[h, earth, elab, eq], rt=1.0)
            self.play(LaggedStart(*[FadeIn(s_) for s_ in sats], lag_ratio=0.5), run_time=1.8)
            self.at(t, T[1][0])
            self.play(Indicate(sats[2][1], color=GC, scale_factor=1.4), run_time=1.2)

        qq = MathTex(r"g(400\ \mathrm{km}) = \;?", font_size=MT, color=GC).move_to([RX, -1.6, 0])
        with self.S("Before I show it. The station flies four hundred kilometers up. How strong is gravity there, "
                    "compared with the ground?", tone="question") as t:
            self.seq(t, [(FadeIn(qq), 1.0)])
        self.wait(PAUSE)

        base = -2.6
        bs = Rectangle(width=0.8, height=G_SURF * 0.33, stroke_width=0, fill_color=GC, fill_opacity=0.85)
        bs.move_to([RX - 2.2, base + G_SURF * 0.33 / 2, 0])
        bo = Rectangle(width=0.8, height=G_400 * 0.33, stroke_width=0, fill_color=GC, fill_opacity=0.85)
        bo.move_to([RX + 1.0, base + G_400 * 0.33 / 2, 0])
        ln = Line([RX - 2.6, base, 0], [RX + 2.6, base, 0], color=GREY_B, stroke_width=4)
        vs = MathTex(rf"{G_SURF:.1f}", font_size=MS).next_to(bs, RIGHT, buff=0.2).align_to(bs, UP)
        vo = MathTex(rf"{G_400:.1f}", font_size=MS).next_to(bo, RIGHT, buff=0.2).align_to(bo, UP)
        ls = Text("surface", font_size=TS, color=GREY_B).next_to(vs, DOWN, buff=0.15).align_to(vs, LEFT)
        lo = Text("400 km", font_size=TS, color=GREY_B).next_to(vo, DOWN, buff=0.15).align_to(vo, LEFT)
        un = MathTex(r"\mathrm{m/s^2}", font_size=MS, color=GREY_B).move_to([RX, 2.3, 0])
        pc = MathTex(rf"\approx {100 * G_400 / G_SURF:.0f}\,\%", font_size=MT, color=GC).move_to([RX + 1.3, 1.1, 0])
        txt = ("Let's compute it. At the surface, mu over r squared gives nine point eight meters per second squared. "
               "Four hundred kilometers up, it is still about eight point seven. That is almost ninety percent.")
        with self.S(txt, cite="Vallado §1.3.5, p. 31") as t:
            T = self.sent_times(t, txt)
            self.swap([Create(ln), FadeIn(un)], keep=[h, earth, elab, sats], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(bs), FadeIn(vs), FadeIn(ls), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(bo), FadeIn(vo), FadeIn(lo), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(pc), run_time=1.0)
            with self.key_after(t, "Gravity in orbit is not weak at all. The acceleration is minus mu r, over r cubed.",
                                cite="Vallado §1.3, p. 23, Eq. (1-14)") as t2:
                self.seq(t2, [(Indicate(VGroup(bo, vo), color=WHITE, scale_factor=1.1), 1.5)])

        xs = MathTex(r"\mathbf x = \begin{bmatrix}\mathbf r\\ \mathbf v\end{bmatrix}", font_size=MT).move_to([RX - 1.9, 1.2, 0])
        xd = MathTex(r"\dot{\mathbf x} = \begin{bmatrix}\mathbf v\\ -\mu\,\mathbf r/r^3\end{bmatrix}",
                     font_size=MT).move_to([RX + 1.2, 1.2, 0])
        six = Text("six first-order equations", font_size=TS, color=GREY_B).move_to([RX, -0.3, 0])
        cow = MathTex(r"\text{Module 4: } -\frac{\mu}{r^3}\mathbf r + \mathbf a_\text{pert}", font_size=MS,
                      color=GREY_B).move_to([RX, -1.6, 0])
        cl = Text("Cowell's formulation", font_size=TS, color=GREY_B).next_to(cow, DOWN, buff=0.25)
        txt = ("For a computer, write it as six first order equations. The state holds position and velocity. Its "
               "derivative holds the velocity, and the gravity term. In Module four, the perturbations simply add to "
               "this acceleration. Vallado calls this Cowell's formulation.")
        with self.S(txt, cite="Vallado §8.4, pp. 525–526, Eq. (8-3)") as t:
            T = self.sent_times(t, txt)
            sat2 = Dot(sp, radius=0.13, color=WHITE)
            vv = arrow2(sp, sp + np.array([-1.1, 0.9, 0]), VC, 6, 0.22)
            vl = MathTex(r"\mathbf v", font_size=MS, color=VC).next_to(vv.get_end(), LEFT, buff=0.15)
            self.swap([FadeIn(six), FadeIn(sat2), GrowArrow(rv), FadeIn(rl)], keep=[h, earth, elab], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(xs), GrowArrow(vv), FadeIn(vl), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(xd), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(cow), run_time=1.0)
            self.at(t, T[4][0])
            self.play(FadeIn(cl), run_time=0.8)

    # ==================================================================
    # 2 · Angular momentum: a flat orbit
    # ==================================================================
    def ch_h(self):
        h = self.heading("2 · Angular momentum: a flat orbit")
        earth, orb = self.orbit_picture()
        tt = ValueTracker(0.0)
        sat = self.sat_group(tt)
        start = VGroup(MathTex(r"r_0 = 7000\ \mathrm{km}", font_size=MS),
                       MathTex(rf"v_0 = {V0 / 1e3:.1f}\ \mathrm{{km/s}}", font_size=MS, color=VC)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to([RX, 1.9, 0])
        hx = MathTex(r"\mathbf h = \mathbf r \times \mathbf v", font_size=MT, color=HC).move_to([RX, 0.4, 0])
        hv = MathTex(rf"h = {H / 1e6:,.0f}".replace(",", r"\,") + r"\ \mathrm{km^2/s}", font_size=MS,
                     color=HC).move_to([RX, -0.6, 0])
        scale = Text("to scale", font_size=TS, color=GREY_B).move_to([LX - 2.2, 2.4, 0])
        txt = ("Here is our example orbit. It starts seven thousand kilometers from the Earth's center, at nine point "
               "four kilometers per second. Cross r with v. The result h is the specific angular momentum.")
        with self.S(txt, cite="Vallado §1.3.2, p. 24, Eq. (1-15)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(earth), FadeIn(scale)], rt=1.0)
            self.play(Create(orb), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(sat), FadeIn(start), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Write(hx), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(hv), run_time=1.0)

        hs = hsym(OC + np.array([-1.0, 1.25, 0]))
        hl = MathTex(r"\mathbf h", font_size=MS, color=HC).next_to(hs, LEFT, buff=0.15)
        hc = MathTex(r"\mathbf h = \text{constant}", font_size=MT, color=HC).move_to(hx)
        plane = Text("r and v stay in one plane", font_size=TS).move_to([RX, -1.9, 0])
        oos = Text("h: out of the screen", font_size=TS, color=HC).move_to([RX, -0.6, 0])
        txt = ("Gravity pulls along r, so it cannot change h. h stays constant. It is perpendicular to both r and v. "
               "So the satellite never leaves one plane, the orbital plane.")
        with self.S(txt, cite="Vallado §1.3.2, p. 24, Eq. (1-15)") as t:
            T = self.sent_times(t, txt)
            self.play(ReplacementTransform(hx, hc), FadeOut(hv), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(hs), FadeIn(hl), FadeIn(oos), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(plane), tt.animate.set_value(T_ORB), run_time=max(1.5, t.remaining - 0.3),
                      rate_func=linear)

        tt.set_value(0.0)
        cols = [HC, YELLOW]
        wedges = VGroup()
        for k in range(N_WEDGE):
            pts = [orb_pt(p) for p in wedge_pts(k)]
            w = Polygon(*pts, stroke_width=0, fill_color=cols[k % 2], fill_opacity=0.45)
            w.audit_ok = True
            wedges.add(w)
        area = MathTex(r"dt = \frac{2}{h}\,dA", font_size=MT).move_to([RX, -0.6, 0])
        eq_t = Text("equal times: equal areas", font_size=TS, color=YELLOW).move_to([RX, -1.9, 0])
        txt = ("There is more. h also sets how fast the line to the satellite sweeps out area. Equal areas in equal "
               "times. That is Kepler's second law.")
        with self.S(txt, cite="Vallado §1.3.5, pp. 29–30") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(area)], keep=[h, earth, orb, scale, hs, hl, hc, sat], rt=1.0)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[FadeIn(w) for w in wedges], lag_ratio=0.4), FadeIn(eq_t), run_time=2.4)

        qf = MathTex(r"\text{fastest where?}", font_size=MT, color=VC).move_to([RX, -1.9, 0])
        with self.S("Time for a quick check. Where does the satellite move fastest?", tone="question") as t:
            self.swap([FadeIn(qf)], keep=[h, earth, orb, scale, hs, hl, hc, sat, area, wedges], rt=1.0)
        self.wait(QPAUSE)

        pa = orb_pt([RA * -1, 0])
        vpa = arrow2(pa, pa + V_SCALE * VA / 1e3 * DOWN, VC, 6, 0.2)
        lp = MathTex(rf"{V0 / 1e3:.1f}\ \mathrm{{km/s}}", font_size=MS, color=VC).move_to(orb_pt([RP, 0]) + np.array([1.05, 1.2, 0]))
        la = MathTex(rf"{VA / 1e3:.1f}\ \mathrm{{km/s}}", font_size=MS, color=VC).move_to(pa + np.array([1.25, -0.75, 0]))
        hr = MathTex(r"h = r_p v_p = r_a v_a", font_size=MT, color=HC).move_to([RX, -0.6, 0])
        tags = VGroup(Text("periapsis", font_size=TS).move_to(orb_pt([RP, 0]) + np.array([1.0, -0.75, 0])),
                      Text("apoapsis", font_size=TS).move_to(pa + np.array([1.2, 0.4, 0])))
        txt = ("At periapsis, the closest point. There, h is just r times v. The smallest r needs the largest v. Here it "
               "is nine point four kilometers per second, and only two point seven at the far end.")
        with self.S(txt, cite="Vallado §1.2, p. 19, Fig. 1-9; §1.3.2, p. 24, Eqs. (1-16), (1-17)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(tags[0])], keep=[h, earth, orb, scale, hs, hl, hc, sat], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(hr), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(lp), run_time=0.8)
            self.play(FadeIn(tags[1]), GrowArrow(vpa), FadeIn(la), run_time=1.0)
            with self.key_after(t, "h is constant. So the orbit is flat, and the satellite is faster at periapsis than at the far end.",
                                cite="Vallado §1.3.2, p. 24, Eqs. (1-15), (1-17)") as t2:
                self.seq(t2, [(Circumscribe(hc, color=HC, stroke_width=5, buff=0.15), 1.5)])

    # ==================================================================
    # 3 · Energy sets the size
    # ==================================================================
    def ch_energy(self):
        h = self.heading("3 · Energy sets the size")
        earth, orb = self.orbit_picture()
        tt = ValueTracker(0.0)
        sat = self.sat_group(tt, show_r=False)
        form = MathTex(r"\varepsilon = \frac{v^2}{2} - \frac{\mu}{r}", font_size=MT).move_to([RX, 2.25, 0])
        k = 0.028 / 1e6
        y0 = -0.8
        xk, xp, xe = RX - 1.7, RX, RX + 1.7
        base = Line([RX - 2.6, y0, 0], [RX + 2.6, y0, 0], color=GREY_B, stroke_width=4)
        labs = VGroup(MathTex(r"\frac{v^2}{2}", font_size=MS, color=VC).move_to([xk, 1.05, 0]),
                      MathTex(r"-\frac{\mu}{r}", font_size=MS, color=GC).move_to([xp, 1.05, 0]),
                      MathTex(r"\varepsilon", font_size=MS).move_to([xe, 1.05, 0]))
        assert y0 + k * V0 ** 2 / 2 < labs.get_bottom()[1] - 0.1 and labs.get_top()[1] < form.get_bottom()[1] - 0.1 and y0 - k * MU / R0 > CY0 + 0.3

        def bars():
            x = state(tt.get_value())
            ke = x[3:] @ x[3:] / 2
            pe = MU / np.linalg.norm(x[:3])
            g = VGroup(Rectangle(width=0.8, height=max(1e-3, k * ke), stroke_width=0, fill_color=VC, fill_opacity=0.85
                                 ).move_to([xk, y0 + k * ke / 2, 0]),
                       Rectangle(width=0.8, height=k * pe, stroke_width=0, fill_color=GC, fill_opacity=0.85
                                 ).move_to([xp, y0 - k * pe / 2, 0]),
                       Rectangle(width=0.8, height=k * (pe - ke), stroke_width=0, fill_color=WHITE, fill_opacity=0.85
                                 ).move_to([xe, y0 - k * (pe - ke) / 2, 0]))
            return g
        bg = always_redraw(bars)
        txt = ("Next, energy. As the satellite climbs, gravity takes speed away. As it falls, it gives speed back. The "
               "specific mechanical energy, v squared over two minus mu over r, stays constant.")
        with self.S(txt, cite="Vallado §1.3.3, p. 26, Eq. (1-20)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(earth), FadeIn(orb), FadeIn(sat), FadeIn(form), Create(base), FadeIn(labs),
                       FadeIn(bg)], rt=1.2)
            self.play(tt.animate.set_value(T_ORB), run_time=max(2.0, t.remaining - 0.4), rate_func=linear)

        bg.clear_updaters()
        c1 = MathTex(rf"\frac{{9.4^2}}{{2}} = {V0 ** 2 / 2 / 1e6:.2f}", font_size=MS, color=VC)
        c2 = MathTex(rf"\frac{{\mu}}{{7000}} = {MU / R0 / 1e6:.2f}", font_size=MS, color=GC)
        c3 = MathTex(rf"\varepsilon = {EPS / 1e6:.2f}\ \mathrm{{km^2/s^2}}", font_size=MT)
        assert np.isclose(round(V0 ** 2 / 2e6, 2) - round(MU / R0 / 1e6, 2), round(EPS / 1e6, 2))   # displayed sum exact
        VGroup(c1, c2, c3).arrange(DOWN, buff=0.45).move_to([RX, -0.6, 0])
        txt = ("Let's compute it for our example. Nine point four squared over two is about forty four. Mu over seven "
               "thousand is about fifty seven. So epsilon is about minus thirteen, in kilometers squared per second "
               "squared.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(c1)], keep=[h, earth, orb, sat, form], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(c2), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(c3), run_time=1.0)

        e2 = MathTex(r"\varepsilon = -\frac{\mu}{2a}", font_size=MT).move_to([RX, 2.0, 0])
        ax = Line(OC, orb_pt([RP, 0]), color=VC, stroke_width=7)
        ax.audit_ok = True
        al = MathTex(r"a", font_size=MS, color=VC).move_to(OC + np.array([-0.05, 0.38, 0]))
        cdot = Dot(OC, radius=0.08, color=VC)
        av = MathTex(rf"a = {A / 1e3:,.0f}".replace(",", r"\,") + r"\ \mathrm{km}", font_size=MS, color=VC
                     ).move_to([RX, 0.6, 0])
        d1 = Text("vis-viva: derivation D1", font_size=TS, color=GREY_B).move_to([RX, -1.0, 0])
        if d1.width > RBOX[1] - RBOX[0] - 0.2:
            d1.scale_to_fit_width(RBOX[1] - RBOX[0] - 0.2)
            self.mark_small(d1)
        txt = ("Here is the surprise. The energy depends on the semi-major axis alone. Epsilon equals minus mu, over "
               "twice the semi-major axis. For our orbit, that is about fifteen thousand six hundred kilometers. Combine "
               "the two energy formulas, and you get the vis viva equation for the speed. Derive it yourself, in "
               "derivation D one.")
        with self.S(txt, cite="Vallado §1.3.3, p. 27, Eqs. (1-21), (1-22)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(e2)], keep=[h, earth, orb, sat], rt=1.0)
            self.at(t, T[2][0])
            self.play(Create(ax), FadeIn(cdot), FadeIn(al), FadeIn(av), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(d1), run_time=1.0)

        # two special speeds on a number line (7 .. 11 km/s)
        def X(v):
            return RX - 2.6 + (v / 1e3 - 7.0) / 4.0 * 5.2
        nl = Line([X(7e3), -0.6, 0], [X(11e3), -0.6, 0], color=GREY_B, stroke_width=5)
        ticks = VGroup(*[Line([X(v * 1e3), -0.75, 0], [X(v * 1e3), -0.45, 0], color=GREY_B, stroke_width=4)
                         for v in (7, 8, 9, 10, 11)])
        tl = VGroup(*[MathTex(str(v), font_size=MS, color=GREY_B).move_to([X(v * 1e3), -1.15, 0]) for v in (7, 9, 11)])
        unit = MathTex(r"\mathrm{km/s}", font_size=MS, color=GREY_B).move_to([X(10e3), -1.15, 0])
        fc = MathTex(r"v_c = \sqrt{\mu/r}", font_size=MS, color=HC).move_to([RX - 1.35, 1.0, 0])
        fe = MathTex(r"v_{esc} = \sqrt{2\mu/r}", font_size=MS, color=GC).move_to([RX + 1.45, 1.0, 0])
        mc = VGroup(Dot([X(V_C), -0.6, 0], radius=0.13, color=HC),
                    MathTex(f"{V_C / 1e3:.2f}", font_size=MS, color=HC).move_to([X(V_C), 0.0, 0]))
        me = VGroup(Dot([X(V_ESC), -0.6, 0], radius=0.13, color=GC),
                    MathTex(f"{V_ESC / 1e3:.2f}", font_size=MS, color=GC).move_to([X(V_ESC), 0.0, 0]))
        mo = VGroup(Dot([X(V0), -0.6, 0], radius=0.13, color=VC),
                    MathTex(f"{V0 / 1e3:.1f}", font_size=MS, color=VC).move_to([X(V0), -1.85, 0]))
        at7 = Text("at r = 7000 km", font_size=TS, color=GREY_B).move_to([RX, -2.6, 0])
        txt = ("Two special speeds follow. On a circle, v is the square root of mu over r. The escape speed is the "
               "square root of two mu over r. At seven thousand kilometers, that is seven point five five, and ten "
               "point six seven kilometers per second.")
        with self.S(txt, cite="Vallado §1.3.6, p. 33, Eqs. (1-33), (1-34)") as t:
            T = self.sent_times(t, txt)
            self.swap([Create(nl), FadeIn(ticks), FadeIn(tl), FadeIn(unit), FadeIn(mo)],
                      keep=[h, earth, orb, sat, e2, ax, cdot, al], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(fc), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(fe), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(mc), FadeIn(at7), run_time=0.9)
            self.play(FadeIn(me), run_time=0.9)

        kp = MathTex(r"T = 2\pi\sqrt{\frac{a^3}{\mu}}", font_size=MT).move_to([RX, 1.75, 0])
        r1 = MathTex(rf"\text{{our orbit: }}{T_ORB / 60:.0f}\ \mathrm{{min}}", font_size=MS).move_to([RX, 0.2, 0])
        r2 = MathTex(rf"\text{{ISS: }} a = {A_ISS:,.0f}".replace(",", r"\,") + rf"\ \mathrm{{km}} \to {T_ISS:.1f}\ \mathrm{{min}}",
                     font_size=MS, color=HC).move_to([RX, -0.9, 0])
        r3 = MathTex(rf"\text{{table: }} 1440 / 15.56 = {T_ISS_TABLE:.1f}\ \mathrm{{min}}", font_size=MS,
                     color=HC).move_to([RX, -2.0, 0])
        for m in (r2, r3):
            if m.width > RBOX[1] - RBOX[0] - 0.2:
                m.scale_to_fit_width(RBOX[1] - RBOX[0] - 0.2)
                self.mark_small(m)
        txt = ("And the period. Kepler's third law says T is two pi, times the square root of the semi-major axis "
               "cubed, over mu. It depends on the semi-major axis only. Our orbit takes about three hundred twenty four "
               "minutes. For the station, it gives ninety two and a half minutes. The table's fifteen and a half "
               "orbits per day give the same.")
        with self.S(txt, cite="Vallado §1.3.5, p. 30, Eq. (1-26); §9.10, p. 726, Table 9-4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(kp)], keep=[h, earth, orb, sat, ax, cdot, al], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(r1), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(r2), run_time=1.0)
            self.at(t, T[4][0])
            self.play(FadeIn(r3), run_time=1.0)

        qd = MathTex(r"a \to 2a:\quad T \to \;?", font_size=MT, color=VC).move_to([RX, -0.6, 0])
        with self.S("Time for a quick check. You double the semi-major axis. How much longer is the period?",
                    tone="question") as t:
            self.swap([FadeIn(qd)], keep=[h, earth, orb, sat, ax, cdot, al, kp], rt=1.0)
        self.wait(QPAUSE)

        qa = MathTex(rf"a \to 2a:\quad T \to {K_DOUBLE:.2f}\,T", font_size=MT, color=VC).move_to(qd)
        why = MathTex(r"\sqrt{2^3} = \sqrt{8}", font_size=MS).move_to([RX, -1.9, 0])
        txt = "About two point eight times. The cube grows eight fold. And the square root of eight is about two point eight."
        with self.S(txt, cite="Vallado §1.3.5, p. 30, Eq. (1-26)") as t:
            T = self.sent_times(t, txt)
            self.play(ReplacementTransform(qd, qa), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(why), run_time=1.0)
            with self.key_after(t, "Energy and period depend on the semi-major axis alone.",
                                cite="Vallado §1.3.3, p. 27, Eq. (1-21); §1.3.5, p. 30, Eq. (1-26)") as t2:
                self.seq(t2, [(Indicate(VGroup(ax, al), color=VC, scale_factor=1.1), 1.5)])

    # ==================================================================
    # 4 · The eccentricity vector and the conic
    # ==================================================================
    def ch_ecc(self):
        h = self.heading("4 · The eccentricity vector and the conic")
        earth, orb = self.orbit_picture()
        tt = ValueTracker(0.0)
        sat = self.sat_group(tt, show_r=False, show_e=True)
        ef = MathTex(r"\mathbf e = \frac{\mathbf v\times\mathbf h}{\mu} - \frac{\mathbf r}{r}", font_size=MT,
                     color=EC).move_to([RX, 1.9, 0])
        pts = Text("points to periapsis", font_size=TS, color=EC).move_to([RX, 0.55, 0])
        own = Text("constant: show it yourself", font_size=TS, color=GREY_B).move_to([RX, -0.2, 0])
        el = MathTex(r"\mathbf e", font_size=MS, color=EC).move_to(FOC + np.array([0.75, -0.32, 0]))
        txt = ("The third constant is a vector. Take v cross h over mu, and subtract the unit vector along r. This "
               "eccentricity vector stays constant. It lies in the orbit plane, and it always points to periapsis. "
               "Show for yourself that it does not change.")
        with self.S(txt, cite="Vallado §2.4.1, pp. 97–98, Eq. (2-78); §1.3.4, p. 28, Eq. (1-23)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(earth), FadeIn(orb)], rt=1.0)
            self.at(t, T[1][0])
            self.play(Write(ef), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(sat), FadeIn(el), run_time=1.0)
            self.play(tt.animate.set_value(0.62 * T_ORB), run_time=max(1.5, T[3][0] - (self.renderer.time - t.start)),
                      rate_func=linear)
            self.at(t, T[3][0])
            self.play(FadeIn(pts), run_time=0.8)
            self.at(t, T[4][0])
            self.play(FadeIn(own), run_time=0.8)

        ev = MathTex(rf"|\mathbf e| = e = {E:.2f}", font_size=MT, color=EC).move_to([RX, -1.1, 0])
        ci = MathTex(r"\text{circle: } \mathbf e = \mathbf 0", font_size=MS, color=GREY_B).move_to([RX, -2.2, 0])
        txt = "Its length is the eccentricity, e. For our orbit, e is about zero point five five. For a circle, the vector is zero."
        with self.S(txt, cite="Vallado §2.4.1, p. 98") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(ev), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(ci), run_time=1.0)

        # true anomaly and the conic equation
        x = state(tt.get_value())
        nu = np.arctan2(x[1], x[0]) % (2 * np.pi)
        assert np.radians(150) < nu < np.radians(200)
        arc = Arc(radius=0.55, start_angle=0, angle=nu, arc_center=FOC, color=WHITE, stroke_width=5)
        arc.audit_ok = True
        rr = arrow2(FOC, orb_pt(x[:2]), RC, 6, 0.22)
        rr.audit_ok = True
        nl = MathTex(r"\nu", font_size=MS).move_to(FOC + 0.85 * np.array([np.cos(nu / 2), np.sin(nu / 2), 0]))
        cf = MathTex(r"r = \frac{p}{1 + e\cos\nu}", font_size=MT).move_to([RX, 0.6, 0])
        pf = MathTex(r"p = \frac{h^2}{\mu}", font_size=MT).move_to([RX, -1.1, 0])
        txt = ("Now dot e with r, and call the angle between them the true anomaly, nu. A line of algebra gives the "
               "shape. r equals p over one plus e cosine nu. Here p is h squared over mu.")
        with self.S(txt, cite="Vallado §1.3.4, pp. 28–29, Eqs. (1-19), (1-24)") as t:
            T = self.sent_times(t, txt)
            self.swap([GrowArrow(rr)], keep=[h, earth, orb, sat, el, ef], rt=1.0)
            self.play(Create(arc), FadeIn(nl), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(cf), run_time=1.2)
            self.play(FadeIn(pf), run_time=1.0)

        foc = Text("Earth: at one focus", font_size=TS).move_to([RX, -2.4, 0])
        n0 = MathTex(r"\nu = 0", font_size=MS, color=EC).move_to(orb_pt([RP, 0]) + np.array([0.7, -0.45, 0]))
        n180 = MathTex(r"\nu = 180^\circ", font_size=MS).move_to(orb_pt([-RA, 0]) + np.array([1.3, 0.32, 0]))
        txt = ("In plain words, this is a conic section, with the Earth at one focus. At nu equal to zero, you are at "
               "periapsis. At one hundred eighty degrees, you are at apoapsis.")
        with self.S(txt, cite="Vallado §1.1.3, p. 13; §1.2, p. 19, Fig. 1-9; §2.4.1, p. 97", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(FadeIn(foc), Indicate(earth, color=HC, scale_factor=1.05), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(n0), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(n180), run_time=0.9)

        # the conic family at 7000 km
        sf = 1.2 / 7000.0
        fe = np.array([3.3, -0.3, 0])
        pe = fe + np.array([R0 / 1e3 * sf, 0, 0])
        earth2 = earth_disc(fe, R_E / 1e3 * sf)
        vt = ValueTracker(V0)

        def shape_name(e):
            return "circle" if e < 1e-6 else "ellipse" if e < 1 - 1e-6 else "parabola" if e < 1 + 1e-6 else "hyperbola"

        def path():
            p, e, _ = family(vt.get_value())
            if e < 1 - 1e-6:
                nus = np.linspace(-np.pi, np.pi, 721)
            elif e < 1 + 1e-6:
                nus = np.linspace(-np.pi + 0.02, np.pi - 0.02, 1441)
            else:
                ninf = np.arccos(-1 / e)
                nus = np.linspace(-ninf + 1e-3, ninf - 1e-3, 1441)
            xy = conic_xy(p / 1e3, e, nus)
            pts = [fe + sf * np.array([x_, y_, 0]) for x_, y_ in xy]
            g = VGroup(*[polyline(r, VC if e < 1 - 1e-6 else GC, 6) for r in clip_runs(pts, CBOX)])
            v = vt.get_value()
            g.add(arrow2(pe, pe + V_SCALE * v / 1e3 * UP, VC, 6, 0.2))
            g.add(Dot(pe, radius=0.11, color=WHITE))
            for m in g:
                m.audit_ok = True
            return g
        fam = always_redraw(path)

        def readout():
            p, e, eps = family(vt.get_value())
            g = VGroup(MathTex(rf"v = {vt.get_value() / 1e3:.2f}\ \mathrm{{km/s}}", font_size=MS, color=VC),
                       MathTex(rf"\varepsilon = {sgn(eps / 1e6, 1)}\ \mathrm{{km^2/s^2}}", font_size=MS),
                       MathTex(rf"e = {e:.2f}", font_size=MS, color=EC),
                       Text(shape_name(e), font_size=TX, color=YELLOW))
            g[3].small_ok = True          # font 32; the size getter misreads it inside always_redraw
            g.arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([-4.3, 1.0, 0]).align_to([-6.3, 0, 0], LEFT)
            return g
        ro = always_redraw(readout)
        qo = Text("when does it open?", font_size=TX, color=VC).move_to([-4.0, -2.3, 0])
        with self.S("Before I show it. You speed up at seven thousand kilometers. When does the orbit break open?",
                    tone="question") as t:
            self.swap([FadeIn(earth2), FadeIn(fam), FadeIn(ro), FadeIn(qo)], keep=[h], rt=1.2)
        self.wait(PAUSE)

        tab = MathTex(r"\varepsilon = 0,\ e = 1:\ \text{escape speed}", font_size=MS, color=GC).move_to([-3.4, -2.3, 0])
        txt = ("At escape speed. There the energy is exactly zero, e is one, and the ellipse becomes a parabola. Any "
               "faster, the energy is positive, e is greater than one, and the path is a hyperbola. Its semi-major axis "
               "is negative.")
        with self.S(txt, cite="Vallado §1.2, p. 20, Table 1-1; §1.3.3, pp. 26–27, Eq. (1-21); §1.3.6, p. 33, Eq. (1-34)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(qo), run_time=0.5)
            self.play(vt.animate.set_value(V_ESC), run_time=3.0, rate_func=smooth)
            self.play(FadeIn(tab), run_time=0.8)
            self.at(t, T[1][0])
            self.play(vt.animate.set_value(V_FAST), run_time=2.0)

        # J2 preview: the eccentricity vector turns (sketch)
        sk_e, sk_o = self.orbit_picture()
        tt2 = ValueTracker(0.0)
        sk_s = self.sat_group(tt2, show_r=False, show_v=False, show_e=True)
        turn = VGroup(sk_o, sk_s)
        m4 = VGroup(Text("Module 4: J2 moves the perigee", font_size=TS, color=EC),
                    Text("(at most inclinations)", font_size=TS, color=EC),
                    Text("sketch, angle exaggerated", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.25)
        m4.move_to([RX, 0.0, 0])
        if m4.width > RBOX[1] - RBOX[0] - 0.3:
            m4.scale_to_fit_width(RBOX[1] - RBOX[0] - 0.3)
            self.mark_small(m4)
        with self.key_after(t, "One constant vector sets the shape and its direction. In Module four, J two makes the "
                               "perigee move, at most inclinations. Then e turns with it.",
                            cite="Vallado §2.4.1, p. 98; §9.6.1, p. 660") as t2:
            T2 = self.sent_times(t2, "One constant vector sets the shape and its direction. In Module four, J two makes "
                                     "the perigee move, at most inclinations. Then e turns with it.", "key")
            self.swap([FadeIn(sk_e), FadeIn(sk_o), FadeIn(sk_s)], keep=[h], rt=1.0)
            self.at(t2, T2[1][0])
            self.play(FadeIn(m4), run_time=0.8)
            sk_s.clear_updaters()
            self.play(Rotate(turn, angle=np.radians(-20), about_point=FOC), run_time=max(1.5, t2.remaining - 0.3))

    # ==================================================================
    # 5 · Check your propagator
    # ==================================================================
    def ch_check(self):
        h = self.heading("5 · Check your propagator")
        earth, orb = self.orbit_picture()
        tt = ValueTracker(0.3 * T_ORB)
        sat = self.sat_group(tt, show_r=False, show_v=False)
        inv = VGroup(MathTex(r"\mathbf h", font_size=MT, color=HC), MathTex(r"\varepsilon", font_size=MT),
                     MathTex(r"\mathbf e", font_size=MT, color=EC)).arrange(RIGHT, buff=0.9).move_to([RX, 1.8, 0])
        must = Text("must stay constant", font_size=TS).move_to([RX, 0.9, 0])
        bud = Text("their drift = your error budget", font_size=TX, color=YELLOW).move_to([RX, -0.6, 0])
        if bud.width > RBOX[1] - RBOX[0] - 0.2:
            bud.scale_to_fit_width(RBOX[1] - RBOX[0] - 0.2)
            self.mark_small(bud)
        txt = ("Now integrate the equation. Every integrator makes errors, from truncation and round off. But h, "
               "epsilon and e must stay constant. So their drift is your error budget.")
        with self.S(txt, cite="Vallado §8.2, p. 520; §1.3.2, p. 24, Eq. (1-15); §1.3.3, p. 26, Eq. (1-20); §2.4.1, p. 98") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h), FadeIn(earth), FadeIn(orb), FadeIn(sat)], rt=1.0)
            self.play(tt.animate.set_value(1.3 * T_ORB), run_time=2.0, rate_func=linear)
            self.at(t, T[2][0])
            self.play(FadeIn(inv), FadeIn(must), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(bud), run_time=1.0)

        ch = VGroup(MathTex(r"\delta\varepsilon/|\varepsilon| = 10^{-6}", font_size=MS),
                    MathTex(r"\delta a/a = 10^{-6}", font_size=MS, color=VC),
                    MathTex(rf"\delta T/T = {DT / DELTA:.1f}\times 10^{{-6}}", font_size=MS),
                    MathTex(rf"\delta T = {DT * T_ORB:.3f}\ \mathrm{{s\ per\ orbit}}", font_size=MS, color=YELLOW)
                    ).arrange(DOWN, buff=0.35).move_to([RX, -0.2, 0])
        txt = ("Why does energy matter so much? Say your energy is off by one part in a million. Then the semi-major "
               "axis is off by one part in a million too, and the period by one and a half parts. For our orbit, that "
               "is three hundredths of a second per orbit.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ch[0])], keep=[h, earth, orb, sat], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(ch[1]), run_time=0.9)
            self.play(FadeIn(ch[2]), run_time=0.9)
            self.at(t, T[3][0])
            self.play(FadeIn(ch[3]), run_time=0.9)

        # lateness after N orbits (computed), on axes in the right half
        ox, oy, wx, wy = RX - 2.3, -2.3, 4.6, 3.3

        def P2(n, s_):
            return np.array([ox + wx * n / 1000, oy + wy * s_ / 60, 0])
        axes = VGroup(arrow2(P2(0, 0), P2(1080, 0), GREY_B, 5, 0.2), arrow2(P2(0, 0), P2(0, 66), GREY_B, 5, 0.2))
        xl = Text("orbits", font_size=TS, color=GREY_B).move_to(P2(500, 0) + 0.45 * DOWN)
        yl = Text("late (s)", font_size=TS, color=GREY_B).move_to(P2(0, 66) + np.array([1.0, 0.1, 0]))
        t1000 = MathTex("1000", font_size=MS, color=GREY_B).move_to(P2(1000, 0) + 0.45 * DOWN + 0.2 * RIGHT)
        l1 = polyline([P2(n, late(DELTA, n)[2]) for n in np.linspace(0, 1000, 11)], YELLOW, 7)
        v1 = MathTex(rf"{LATE1:.0f}\ \mathrm{{s}}", font_size=MS, color=YELLOW).move_to(P2(1000, LATE1) + np.array([0.3, -0.5, 0]))
        # the late satellite on the orbit (gap drawn large)
        x_ref, x_late = state(0.42 * T_ORB), state(0.39 * T_ORB)
        d_ref = Dot(orb_pt(x_ref[:2]), radius=0.13, color=WHITE)
        d_late = Dot(orb_pt(x_late[:2]), radius=0.13, color=YELLOW)
        gap = Text("gap drawn large", font_size=TS, color=GREY_B).move_to([LX - 1.1, 2.45, 0])
        txt = ("The error adds up, orbit after orbit. After a thousand orbits, the satellite is about half a minute "
               "late along its track. A constant energy error gives an along track error that grows linearly in time.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(axes), FadeIn(xl), FadeIn(yl), FadeIn(t1000)], keep=[h, earth, orb], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(l1), FadeIn(v1), FadeIn(d_ref), FadeIn(d_late), FadeIn(gap), run_time=2.0)
            self.at(t, T[2][0])
            self.play(Indicate(l1, color=YELLOW, scale_factor=1.05), run_time=1.2)

        q2 = MathTex(r"\delta\varepsilon/|\varepsilon| = 2\times 10^{-6}:\ \ ?", font_size=MS, color=GC).move_to([RX, 2.3, 0])
        with self.S("Time for a quick check. Your energy is off by two parts in a million. How late are you after a "
                    "thousand orbits?", tone="question") as t:
            self.seq(t, [(FadeIn(q2), 1.0)])
        self.wait(QPAUSE)

        l2 = polyline([P2(n, late(2 * DELTA, n)[2]) for n in np.linspace(0, 1000, 11)], GC, 7)
        v2 = MathTex(rf"{LATE2:.0f}\ \mathrm{{s}}", font_size=MS, color=GC).move_to(P2(700, late(2 * DELTA, 700)[2]) + np.array([-0.7, 0.4, 0]))
        rep = VGroup(Text("Report every propagation", font_size=40, color=YELLOW),
                     Text("1 · the integrator", font_size=TX),
                     Text("2 · the tolerances", font_size=TX),
                     MathTex(r"3 \cdot \text{ the drift of } \mathbf h,\ \varepsilon,\ \mathbf e", font_size=MT)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to(center_of(CBOX))
        txt = "About one minute. Twice the error, twice the delay, and still a straight line."
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(Create(l2), FadeIn(v2), run_time=1.5)
            with self.key_after(t, "So when you report a propagation, state the integrator, the tolerances, and the "
                                   "drift of h, e and epsilon.", cite=None) as t2:
                self.swap([FadeIn(rep)], keep=[h], rt=1.2)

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
        # 1: the equation (gravity toward the centre)
        c = mid(0)
        e1 = earth_disc(c + np.array([-0.9, -0.3, 0]), 0.45)
        sp = c + np.array([1.0, 0.55, 0])
        u = (e1.get_center() - sp) / np.linalg.norm(e1.get_center() - sp)
        g = VGroup(e1, Dot(sp, radius=0.1, color=WHITE), arrow2(sp + 0.15 * u, sp + 0.95 * u, GC, 6, 0.2))
        out.append(VGroup(g, cap(0, MathTex(r"\ddot{\mathbf r} = -\mu\,\mathbf r/r^3", font_size=MS))))
        # 2: flat orbit, equal areas
        c = mid(1)
        s_ = 0.75 / (A / 1e3)
        f2 = c + np.array([0.75 * E, 0, 0])
        ell = smooth_curve([f2 + s_ * np.array([x_ / 1e3, y_ / 1e3, 0]) for x_, y_ in
                      (state(t)[:2] for t in np.linspace(0, T_ORB, 121))], GREY_B, 4)
        w1 = Polygon(*[f2 + s_ * np.array([p[0] / 1e3, p[1] / 1e3, 0]) for p in wedge_pts(0)], stroke_width=0,
                     fill_color=HC, fill_opacity=0.6)
        w2 = Polygon(*[f2 + s_ * np.array([p[0] / 1e3, p[1] / 1e3, 0]) for p in wedge_pts(4)], stroke_width=0,
                     fill_color=YELLOW, fill_opacity=0.6)
        g = VGroup(w1, w2, ell, hsym(c + np.array([-1.25, 0.55, 0]), 0.15))
        out.append(VGroup(g, cap(1, MathTex(r"\mathbf h = \mathbf r\times\mathbf v\ \text{constant}", font_size=MS))))
        # 3: energy fixes a
        c = mid(2)
        ell3 = Ellipse(width=2.4, height=1.6, color=GREY_B, stroke_width=4).move_to(c)
        ell3.audit_ok = True
        g = VGroup(ell3, Line(c, c + 1.2 * RIGHT, color=VC, stroke_width=6))
        out.append(VGroup(g, cap(2, MathTex(r"\varepsilon = -\mu/(2a)", font_size=MS))))
        # 4: e to periapsis, the conic family
        c = mid(3)
        f4 = c + np.array([0.5, 0, 0])
        g = VGroup(earth_disc(f4, 0.22))
        for ee, col in ((0.0, VC), (0.5, VC), (1.0, GC), (1.4, GC)):
            pp = 0.55 * (1 + ee)
            if ee < 1:
                nus = np.linspace(-np.pi, np.pi, 181)
            else:
                ninf = np.arccos(-1 / ee) if ee > 1 else np.pi
                nus = np.linspace(-ninf + 0.05, ninf - 0.05, 181)
            pts = [f4 + np.array([x_, y_, 0]) for x_, y_ in conic_xy(pp, ee, nus)]
            box = (c[0] - 1.9, c[0] + 1.9, c[1] - 1.0, c[1] + 1.0)
            for r in clip_runs(pts, box, 0.0):
                pl = polyline(r, col, 4)
                pl.audit_ok = True
                g.add(pl)
        g.add(arrow2(f4, f4 + 0.5 * RIGHT, EC, 6, 0.16))
        out.append(VGroup(g, cap(3, MathTex(r"\mathbf e \to \text{periapsis}", font_size=MS))))
        # 5: lateness line
        c = mid(4)
        g = VGroup(Line(c + np.array([-1.3, -0.8, 0]), c + np.array([1.3, -0.8, 0]), color=GREY_B, stroke_width=4),
                   Line(c + np.array([-1.3, -0.8, 0]), c + np.array([-1.3, 0.9, 0]), color=GREY_B, stroke_width=4),
                   polyline([c + np.array([-1.3, -0.8, 0]), c + np.array([1.2, 0.6, 0])], YELLOW, 6))
        out.append(VGroup(g, cap(4, Text("drift = error budget", font_size=TS))))
        return out

    def ch_recap(self):
        h = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(h)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("One equation, minus mu r over r cubed. h is constant, so the orbit is flat. Energy fixes the semi-major "
               "axis, and the semi-major axis fixes the period.")
        with self.S(txt, cite="Vallado §1.3, p. 23, Eq. (1-14); §1.3.2, p. 24, Eq. (1-15); §1.3.3, p. 27, Eq. (1-21); "
                              "§1.3.5, p. 30, Eq. (1-26)", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][1], color=GC, scale_factor=1.1), run_time=0.9)
            for k in range(1, 3):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)
        txt = "The eccentricity vector points to periapsis and sets the shape. And the drift of the three constants measures your integrator."
        with self.S(txt, cite="Vallado §2.4.1, p. 98; §1.2, p. 20, Table 1-1", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(FadeIn(th[3], scale=0.9), run_time=0.9)
            self.at(t, max(0.0, T[1][0] - 0.3))
            self.play(FadeIn(th[4], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=VC),
                     Text("energy error: predict first  ·  D1, D2  ·  gnclab check m03.L1", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.45).move_to(center_of(CBOX))
        if nxt[1].width > CX1 - CX0 - 0.3:
            nxt[1].scale_to_fit_width(CX1 - CX0 - 0.3)
            self.mark_small(nxt[1])
        with self.S("Next, open the lesson notebook. Integrate a low orbit for one day. Before you run it, sketch the "
                    "energy error you expect. Then derive D one and D two on paper, and run the lesson check.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
