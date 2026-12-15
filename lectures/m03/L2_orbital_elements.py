"""m03.L2 - Classical orbital elements (animated lecture).

Built on the approved M01 lectures and M03 L1 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y > 3.70, top right, above the heading (never content)

Rules kept by the code (as in M01-M03):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy from the same values the
  narration uses (asserted below): the example state is built from round
  elements, rounded to the digits shown, and converted back;
- 3-D pictures are orthographic projections (class View, as in M01 L1) with a
  depth test: what lies behind the Earth is hidden, what lies below the equator
  is drawn dimmer;
- after every animation a layout check reports content outside the grid,
  text below the phone minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m03.py, lesson m03 L2): the lecture does not say or show
which sign test fixes the quadrant of RAAN, omega, nu, u or the true longitudes (lesson:
"find the right test for each angle yourself"; drills m03.coe-quadrants, m03.special-angles),
and the code below does not contain those tests either: every angle of the examples is an
arc cosine (principal value), and a round trip coe2rv(rv2coe(r, v)) == (r, v) proves that
each example angle lies in [0, 180] deg. It does not write the rotation product of A_PN
(lesson: "work out the order"), the radial velocity (derivation D3) or the flight-path
angle (D4), and it does not answer the lesson's check-yourself questions (no GEO example).
It names D3, D4 and the notebook instead.

Course conventions (lesson m03 L2, Vallado §2.4-2.6): frame N = ECI with x to the vernal
equinox and z to the north pole; PQW with p to periapsis, w along h, q = w x p;
h = r x v, n = z x h, e as in lesson 1; a = -mu/(2 eps); cos i = h_z/h, cos RAAN = n_x/n,
cos omega = n.e/(n e), cos nu = e.r/(e r); r_P, v_P of Vallado Eqs. (2-104), (2-106);
r_N = A_PN^T r_P with A_PN a passive 3-1-3 rotation (Vallado ROT matrices, Eq. 3-15, are
passive like Module 1's). Every cited narration block is listed in L2_orbital_elements.sources.md.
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


# colours (one meaning each, the whole lecture; as in M03 L1)
RC = WHITE                        # position r, true anomaly nu
VC = YELLOW                       # velocity v
HC = "#58c4dd"                    # angular momentum h, inclination i, w axis
EC = GREEN                        # eccentricity vector e, argument of periapsis omega, p and q axes
NC = RED                          # node vector n, RAAN
SC_ = ORANGE                      # the special angles (u, true longitudes)
GREYN = GREY_B                    # frame N, equator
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
# math (numpy only; km, km/s, rad)
# ----------------------------------------------------------------------------
MU = 398600.4418                  # km^3/s^2 (lesson m03 L1: 3.986004418e14 m^3/s^2)
R_E = 6378.137                    # km (lesson m03 L1: 6378137.0 m)
D2R = np.pi / 180


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def R1(a):
    """Vallado Eq. (3-15), ROT1 (passive, as M&C / Module 1)."""
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, s], [0, -s, c]])


def R3(a):
    """Vallado Eq. (3-15), ROT3."""
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])


def a_pn(Om, inc, w):
    """ECI -> PQW. Used only to draw; the lecture does not show this product (lesson exercise)."""
    return R3(w) @ R1(inc) @ R3(Om)


def coe2rv(a, e, inc, Om, w, nu):
    """Vallado §2.6, Eqs. (2-104), (2-106), then r_N = A_PN^T r_P."""
    p = a * (1 - e * e)
    rP = p / (1 + e * np.cos(nu)) * np.array([np.cos(nu), np.sin(nu), 0.0])
    vP = np.sqrt(MU / p) * np.array([-np.sin(nu), e + np.cos(nu), 0.0])
    A = a_pn(Om, inc, w)
    return A.T @ rP, A.T @ vP, rP, vP


def helpers(r, v):
    """Vallado §2.5, Algorithm 9: h, n, e (Eq. 2-78) and the energy."""
    rn = np.linalg.norm(r)
    h = np.cross(r, v)
    n = np.cross([0.0, 0.0, 1.0], h)
    e = ((v @ v - MU / rn) * r - (r @ v) * v) / MU
    eps = v @ v / 2 - MU / rn
    return h, n, e, eps


def principal_elements(r, v):
    """Algorithm 9 with arc cosines only (principal values, 0..180 deg). No quadrant tests:
    each use below is followed by a round-trip check that proves the angles are right."""
    h, n, e, eps = helpers(r, v)
    a = -MU / (2 * eps)
    ang = lambda c: float(np.degrees(np.arccos(np.clip(c, -1, 1))))
    return dict(a=a, e=float(np.linalg.norm(e)),
                i=ang(h[2] / np.linalg.norm(h)),
                Om=ang(n[0] / np.linalg.norm(n)),
                w=ang(n @ e / (np.linalg.norm(n) * np.linalg.norm(e))),
                nu=ang(e @ r / (np.linalg.norm(e) * np.linalg.norm(r))))


def round_trip_ok(el, r, v, tol_r=1e-6, tol_v=1e-9):
    r2_, v2_, _, _ = coe2rv(el["a"], el["e"], el["i"] * D2R, el["Om"] * D2R, el["w"] * D2R, el["nu"] * D2R)
    return np.allclose(r2_, r, atol=tol_r) and np.allclose(v2_, v, atol=tol_v)


# Vallado p. 119: the expanded matrix [IJK/PQW]; its transpose must equal A_PN (passive 3-1-3)
def _ijk_pqw(Om, inc, w):
    cO, sO, ci, si, cw, sw = np.cos(Om), np.sin(Om), np.cos(inc), np.sin(inc), np.cos(w), np.sin(w)
    return np.array([[cO * cw - sO * sw * ci, -cO * sw - sO * cw * ci, sO * si],
                     [sO * cw + cO * sw * ci, -sO * sw + cO * cw * ci, -cO * si],
                     [sw * si, cw * si, ci]])


assert np.allclose(_ijk_pqw(0.7, 1.1, 2.3).T, a_pn(0.7, 1.1, 2.3))
assert np.allclose(R3(0.4) @ R1(0.9), np.array(R3(0.4)) @ np.array(R1(0.9)))

# ---- the example orbit (chapters 1-4): round elements --------------------------------
EX = dict(a=15000.0, e=0.4, i=50.0, Om=40.0, w=60.0, nu=80.0)
_r, _v, RP_EX, VP_EX = coe2rv(EX["a"], EX["e"], EX["i"] * D2R, EX["Om"] * D2R, EX["w"] * D2R, EX["nu"] * D2R)
R_SHOW = np.round(_r, 0)                         # shown in km, no decimals
V_SHOW = np.round(_v, 4)                         # shown in km/s, four decimals
assert np.allclose(R_SHOW, [-10043, -2072, 5801]) and np.allclose(V_SHOW, [-2.9466, -5.1440, -2.4389])
EL_SHOW = principal_elements(R_SHOW, V_SHOW)     # the elements from the numbers on screen
assert round(EL_SHOW["a"]) == 15000 and f"{EL_SHOW['e']:.3f}" == "0.400"
for _k in ("i", "Om", "w", "nu"):
    assert f"{EL_SHOW[_k]:.1f}" == f"{EX[_k]:.1f}", (_k, EL_SHOW[_k])
assert round_trip_ok(principal_elements(_r, _v), _r, _v)          # all four angles in [0, 180]: no flip needed
H_EX, N_EX, E_EX, EPS_EX = helpers(_r, _v)
A_EX = a_pn(EX["Om"] * D2R, EX["i"] * D2R, EX["w"] * D2R)
assert np.allclose(A_EX[0], unit(E_EX)) and np.allclose(A_EX[2], unit(H_EX))      # p along e, w along h
assert np.allclose(np.cross(A_EX[2], A_EX[0]), A_EX[1])                            # q = w x p
assert np.allclose(unit(N_EX), [np.cos(EX["Om"] * D2R), np.sin(EX["Om"] * D2R), 0])  # n points to the node
assert np.allclose(R3(EX["Om"] * D2R)[0], unit(N_EX))                              # first turn: x' to the node
assert np.allclose((R1(EX["i"] * D2R) @ R3(EX["Om"] * D2R))[2], unit(H_EX))        # second turn: z' along h
P_EX = EX["a"] * (1 - EX["e"] ** 2)
RP_SHOW = np.round(RP_EX, 0)
assert np.allclose(RP_SHOW, [2046, 11603, 0]) and np.allclose(np.round(A_EX.T @ RP_EX, 0), R_SHOW)
VP_PERI = coe2rv(EX["a"], EX["e"], EX["i"] * D2R, EX["Om"] * D2R, EX["w"] * D2R, 0.0)[3]
assert abs(VP_PERI[0]) < 1e-12 and VP_PERI[1] > 0                                # at periapsis v is along q

# quick check of chapter 3: 80 deg and 280 deg have the same cosine and the same radius
assert abs(np.cos(80 * D2R) - np.cos(280 * D2R)) < 1e-15
_rm, _, _, _ = coe2rv(EX["a"], EX["e"], EX["i"] * D2R, EX["Om"] * D2R, EX["w"] * D2R, 280 * D2R)
assert abs(np.linalg.norm(_rm) - np.linalg.norm(_r)) < 1e-9

# quick check of chapter 1: i = 120 deg is retrograde: at the node the satellite moves westward
_h120 = np.array([np.sin(120 * D2R) * np.sin(40 * D2R), -np.sin(120 * D2R) * np.cos(40 * D2R), np.cos(120 * D2R)])
_nn = np.array([np.cos(40 * D2R), np.sin(40 * D2R), 0.0])
assert np.cross(_h120, _nn) @ np.cross([0, 0, 1], _nn) < 0                      # against the eastward direction

# ---- the intro element set (Vallado §2.4.2, p. 107) ------------------------------------
TLE = dict(i=51.6190, Om=13.3340, e=0.0005770, w=102.5680, M=257.5950, n=15.59114070)
A_TLE = (MU / (TLE["n"] * 2 * np.pi / 86400) ** 2) ** (1 / 3)
assert abs(A_TLE - 6768.3568) < 1.0                                               # Vallado: a = 6768.3568 km
assert f"{TLE['e']:.5f}" == "0.00058"

# ---- chapter 5: an almost circular orbit and a push of 1 cm/s along the track ----------
NS = dict(a=7000.0, e=1e-6, i=50.0, Om=40.0, w=30.0, nu=110.0)
_rn, _vn, _, _ = coe2rv(NS["a"], NS["e"], NS["i"] * D2R, NS["Om"] * D2R, NS["w"] * D2R, NS["nu"] * D2R)
_s = unit(np.cross(np.cross(_rn, _vn), _rn))                                       # forward, along the track
_vn2 = _vn + 1e-5 * _s                                                             # + 1 cm/s
NS0 = principal_elements(_rn, _vn)
NS1 = principal_elements(_rn, _vn2)
assert round_trip_ok(NS0, _rn, _vn, 1e-6, 1e-9) and round_trip_ok(NS1, _rn, _vn2, 1e-6, 1e-9)
assert f"{NS0['w']:.1f}" == "30.0" and f"{NS0['nu']:.1f}" == "110.0"
assert f"{NS1['w']:.1f}" == "117.8" and f"{NS1['nu']:.1f}" == "22.2"
assert NS1["e"] > 2 * NS0["e"]                     # e changes too: the "e = 1e-6" label is removed after the push
D_W = NS1["w"] - NS0["w"]
assert 85 < D_W < 90 and abs((NS1["nu"] - NS0["nu"]) + D_W) < 1e-6                 # "almost ninety", nu by the same
assert abs((NS1["w"] + NS1["nu"]) - (NS0["w"] + NS0["nu"])) < 1e-6                 # the sum does not move
assert abs(NS1["Om"] - NS0["Om"]) < 1e-9 and abs(NS1["i"] - NS0["i"]) < 1e-9

# ---- time-true motion on the example orbit (dnu/dt = h / r^2, Vallado Eq. 1-18) --------
_hm = np.linalg.norm(H_EX)
T_EX = 2 * np.pi * np.sqrt(EX["a"] ** 3 / MU)
_sol = solve_ivp(lambda t, y: [_hm / (P_EX / (1 + EX["e"] * np.cos(y[0]))) ** 2], (0, T_EX), [EX["nu"] * D2R],
                 rtol=1e-11, atol=1e-12, dense_output=True)
assert abs(_sol.y[0, -1] - (EX["nu"] * D2R + 2 * np.pi)) < 1e-6                   # one period = one revolution


def nu_at(frac):
    """True anomaly (deg) after a fraction of one period, starting at the example."""
    return float(np.degrees(_sol.sol(frac * T_EX)[0]))


# ----------------------------------------------------------------------------
# number formats and drawing helpers
# ----------------------------------------------------------------------------

def sgn(x, d):
    x = float(np.round(x, d)) + 0.0
    return ("-" if x < 0 else r"\phantom{-}") + f"{abs(x):.{d}f}"


def colv(vals, d=2, size=MS, color=WHITE):
    body = r" \\ ".join(sgn(v, d) for v in vals)
    return MathTex(r"\left[\,\begin{array}{r}" + body + r"\end{array}\,\right]", font_size=size, color=color)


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
    m.audit_ok = True
    return m


def dashed(a, b, color, sw=4):
    d = DashedLine(np.asarray(a, float), np.asarray(b, float), color=color, stroke_width=sw, dash_length=0.12)
    d.audit_ok = True
    return d


def hsym(c, r=0.2, color=HC):
    """Vector out of the screen."""
    g = VGroup(Circle(r, color=color, stroke_width=5).move_to(c), Dot(c, radius=0.07, color=color))
    for m in g:
        m.audit_ok = True
    return g


def rot_about(k, v, ang):
    """Turn vector v about unit axis k by ang (rad), right hand (Rodrigues, active; drawing only)."""
    k, v = unit(k), np.asarray(v, float)
    return v * np.cos(ang) + np.cross(k, v) * np.sin(ang) + k * (k @ v) * (1 - np.cos(ang))


VIEW_AE = (-10, 30)    # azimuth, elevation (deg): node, h, e and r all well clear of the line of sight
VIEW_SPECIAL = (-10, 60)   # chapter 5: the equator seen from higher up, x no longer points at the viewer


class View:
    """Orthographic projection (as in M01 L1) with a depth test against the Earth."""

    def __init__(self, az=35, el=22):
        self.az, self.el = az * DEGREES, el * DEGREES
        self.s, self.o = 1.0, np.zeros(3)
        ca, sa, ce, se = np.cos(self.az), np.sin(self.az), np.cos(self.el), np.sin(self.el)
        self.d = np.array([ce * ca, ce * sa, se])          # towards the viewer

    def raw(self, v):
        ca, sa, ce, se = np.cos(self.az), np.sin(self.az), np.cos(self.el), np.sin(self.el)
        v = np.asarray(v, float)
        return np.array([-sa * v[0] + ca * v[1], -se * ca * v[0] - se * sa * v[1] + ce * v[2], 0.0])

    def p(self, v):
        return self.o + self.s * self.raw(v)

    def fit(self, pts, box, pad=0.5):
        P = np.array([self.raw(v) for v in pts])
        w, h = np.ptp(P[:, 0]), np.ptp(P[:, 1])
        bw, bh = box[1] - box[0] - 2 * pad, box[3] - box[2] - 2 * pad
        self.s = min(bw / max(w, 1e-6), bh / max(h, 1e-6))
        c = (P.min(0) + P.max(0)) / 2
        self.o = center_of(box) - self.s * c
        return self

    def hidden(self, P):
        P = np.asarray(P, float)
        return P @ self.d < 0 and np.linalg.norm(self.raw(P)[:2]) < R_E * 1.01

    def start(self, u):
        """Where a ray from the Earth's centre along u becomes visible."""
        u = unit(u)
        if u @ self.d >= 0:
            return R_E * u
        q = np.linalg.norm(self.raw(u)[:2])
        return max(R_E, R_E / max(q, 1e-3)) * 1.02 * u


def curve3(view, pts, color, sw=5, dim_below=True, dim=0.38, hide=0.0):
    """A 3-D polyline, cut into runs: hidden behind the Earth (hide), below the equator (dim)."""
    def op(P):
        if view.hidden(P):
            return hide
        if dim_below and P[2] < -1e-6:
            return dim
        return 1.0
    ops = [op(P) for P in pts]
    g = VGroup()
    run = [pts[0]]
    for k in range(1, len(pts)):
        run.append(pts[k])
        if ops[k] != ops[k - 1] or k == len(pts) - 1:
            o = ops[k - 1]
            if o > 0 and len(run) > 1:
                g.add(polyline([view.p(P) for P in run], color, sw, o))
            run = [pts[k]]
    return g


def orbit_pts(a, e, inc, Om, w, n=241, nus=None):
    A = a_pn(Om * D2R, inc * D2R, w * D2R)
    nus = np.linspace(0, 2 * np.pi, n) if nus is None else nus
    p = a * (1 - e * e)
    rs = p / (1 + e * np.cos(nus))
    return [A.T @ np.array([r * np.cos(t), r * np.sin(t), 0.0]) for r, t in zip(rs, nus)]


def arc3(view, k, u0, ang, rho, color, sw=5, n=40):
    """Arc of radius rho about axis k, from direction u0, over ang (rad)."""
    pts = [rho * unit(rot_about(k, u0, t)) for t in np.linspace(0, ang, n)]
    return curve3(view, pts, color, sw, dim_below=False)


def vec3(view, tip, color, sw=6, tipl=0.22):
    ar = arrow2(view.p(view.start(tip)), view.p(tip), color, sw, tipl)
    ar.audit_ok = True
    return ar


def lab3(view, tex, pos3, color, off=(0, 0), size=MS):
    m = MathTex(tex, font_size=size, color=color)
    m.move_to(view.p(pos3) + np.array([off[0], off[1], 0]))
    return m


class Lecture(LectureScene):
    lecture_id = "m03.L2"
    title = "Classical orbital elements"

    # -- checks (as in M01-M03) ----------------------------------------------------------
    def play(self, *args, **kwargs):
        # live (always_redraw) groups are frozen while they fade in or out: their family may change size
        live = [a.mobject for a in args if isinstance(a, (FadeIn, FadeOut)) and a.mobject.get_updaters()]
        for m in live:
            m.update()
            m.suspend_updating()
        super().play(*args, **kwargs)
        for m in live:
            m.resume_updating()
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

    # -- timing helpers (as in M01-M03) ----------------------------------------------------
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

    def fitw(self, mob, w):
        if mob.width > w:
            mob.scale_to_fit_width(w)
            self.mark_small(mob)
        return mob

    def construct(self):
        self.intro()
        self.ch_plane()
        self.ch_inplane()
        self.ch_rv2coe()
        self.ch_coe2rv()
        self.ch_special()
        self.ch_recap()

    # ==================================================================
    # shared 3-D picture of the example orbit
    # ==================================================================
    def setup_view(self):
        v = View(*VIEW_AE)
        pts = orbit_pts(EX["a"], EX["e"], EX["i"], EX["Om"], EX["w"])
        disc = [22000 * np.array([np.cos(t), np.sin(t), 0]) for t in np.linspace(0, 2 * np.pi, 13)]
        v.fit(pts + disc + [[0, 0, 15500]], LBOX, pad=0.35)
        self.V = v
        return v

    def earth(self, v=None):
        v = v or self.V
        d = Circle(radius=v.s * R_E, color=HC, stroke_width=4, fill_color=EARTH, fill_opacity=1).move_to(v.p([0, 0, 0]))
        d.audit_ok = True
        return d

    def eq_disc(self, v=None, R=22000):
        v = v or self.V
        pts = [v.p(R * np.array([np.cos(t), np.sin(t), 0])) for t in np.linspace(0, 2 * np.pi, 121)]
        m = Polygon(*pts, stroke_color=GREYN, stroke_width=4, stroke_opacity=0.55, fill_color=GREYN, fill_opacity=0.10)
        m.audit_ok = True
        return m

    def axes_n(self, v=None, L=16500, labels=True):
        v = v or self.V
        g = VGroup()
        tips = [np.array([L, 0, 0]), np.array([0, L, 0]), np.array([0, 0, L * 0.94])]
        names = [r"\hat{\mathbf x}", r"\hat{\mathbf y}", r"\hat{\mathbf z}"]
        offs = [(-0.25, -0.3), (0.35, -0.2), (0.0, 0.32)]
        for tp, nm, of in zip(tips, names, offs):
            g.add(vec3(v, tp, GREYN, 6, 0.22))
            if labels:
                g.add(lab3(v, nm, tp, GREYN, of))
        return g

    def orbit3(self, a, e, inc, Om, w, color=HC, sw=5, fill=True, v=None):
        v = v or self.V
        pts = orbit_pts(a, e, inc, Om, w)
        g = VGroup()
        if fill:
            pl = Polygon(*[v.p(P) for P in pts], stroke_width=0, fill_color=color, fill_opacity=0.13)
            pl.audit_ok = True
            g.add(pl)
        g.add(curve3(v, pts, color, sw))
        return g

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 3 · about 8 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.mark_small(card[0])

        # a real element set (Vallado §2.4.2, p. 107), drawn to scale
        v = View(-30, 25)                    # this view shows the 51.6 deg tilt and the near-circular ring
        pts = orbit_pts(A_TLE, TLE["e"], TLE["i"], TLE["Om"], TLE["w"])
        tdisc = [9500 * np.array([np.cos(t), np.sin(t), 0]) for t in np.linspace(0, 2 * np.pi, 13)]
        v.fit(pts + tdisc + [[0, 0, 10500]], (CX0, -0.3, CY0, CY1 - 0.4), pad=0.45)
        eqline = curve3(v, [R_E * np.array([np.cos(t), np.sin(t), 0]) for t in np.linspace(0, 2 * np.pi, 181)],
                        GREYN, 4, dim_below=False, hide=0.3)
        earth = VGroup(self.eq_disc(v, 9500), self.earth(v), eqline, vec3(v, [0, 0, 10000], GREYN, 6, 0.22),
                       lab3(v, r"\hat{\mathbf z}", [0, 0, 10000], GREYN, (0.0, 0.32)))
        orb = curve3(v, pts, YELLOW, 6, dim_below=False, hide=0.35)
        sat_p = orbit_pts(A_TLE, TLE["e"], TLE["i"], TLE["Om"], TLE["w"], nus=np.array([TLE["M"] * D2R]))[0]
        sat = Dot(v.p(sat_p), radius=0.12, color=WHITE)
        rows = VGroup(
            MathTex(rf"i = {TLE['i']:.2f}^\circ", font_size=MS, color=HC),
            MathTex(rf"\Omega = {TLE['Om']:.2f}^\circ", font_size=MS, color=NC),
            MathTex(rf"e = {TLE['e']:.5f}", font_size=MS, color=EC),
            MathTex(rf"\omega = {TLE['w']:.2f}^\circ", font_size=MS, color=EC),
            MathTex(rf"M = {TLE['M']:.2f}^\circ", font_size=MS),
            MathTex(rf"n = {TLE['n']:.2f}\ \mathrm{{rev/day}}", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        rows.move_to([0, 0.35, 0]).align_to([RBOX[0] + 0.35, 0, 0], LEFT)
        src = Text("element set printed in Vallado, p. 107", font_size=TS, color=GREY_B).move_to([RX, -2.75, 0])
        self.fitw(src, RBOX[1] - RBOX[0] - 0.1)
        mnote = Text("(lesson 3)", font_size=TS, color=GREY_B).next_to(rows[4], RIGHT, buff=0.4)

        txt = ("Welcome to lesson two. The United States military uses a compact format for orbits, the two line "
               "element set, and makes these sets available to the public. Here is one, printed in our orbit textbook. "
               "It holds an inclination of fifty one point six degrees, an almost circular shape, and a few more angles.")
        with self.S(txt, cite="Vallado §2.4.2, pp. 105–107") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeOut(card), FadeIn(earth), run_time=1.2)
            self.play(Create(orb), FadeIn(sat), run_time=1.6)
            self.at(t, T[2][0])
            self.play(FadeIn(rows), FadeIn(src), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Indicate(rows[0], color=HC, scale_factor=1.1), run_time=1.0)
            self.play(Indicate(rows[2], color=EC, scale_factor=1.1), run_time=1.0)

        box = SurroundingRectangle(VGroup(rows[0], rows[3]), color=WHITE, buff=0.15, stroke_width=4)
        txt = ("These are close relatives of the classical orbital elements, today's topic. Six numbers, and each one "
               "has a meaning you can picture.")
        with self.S(txt, cite="Vallado §2.4, p. 95; §2.4.2, pp. 105–106") as t:
            T = self.sent_times(t, txt)
            self.play(Create(box), run_time=1.2)
            self.play(FadeIn(mnote), run_time=1.0)

        # where we are ------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module three, lesson two. Next come Kepler's equation and Earth frames. In Module four, "
               "perturbations come in, and five of today's elements change only slowly.")
        with self.S(txt, cite="Vallado §9.2, p. 615") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[1], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Indicate(VGroup(lessons[2], lessons[3]), color=YELLOW, scale_factor=1.05), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Circumscribe(mods[3], color=YELLOW, stroke_width=5, buff=0.1), run_time=1.6)

        # recap of M03 L1 -------------------------------------------------------
        h_back = band_title("From lesson 1")
        th = self.l1_thumbs()
        txt = ("A quick look back at lesson one. The angular momentum h is constant, so the orbit is flat. Energy "
               "fixes the semi-major axis. And the eccentricity vector points to periapsis, the closest point.")
        with self.S(txt, cite="Vallado §1.3.2, p. 24, Eq. (1-15); §1.3.3, p. 27, Eq. (1-21); §2.4.1, p. 98; "
                              "§1.3.4, p. 29, Eq. (1-24)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ turn a state vector into elements, and back", font_size=MS),
            Tex(r"2 $\,\cdot\,$ see which angles need a quadrant check", font_size=MS),
            Tex(r"3 $\,\cdot\,$ handle circular and equatorial orbits", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, turn a state vector into elements, and back. Second, see "
               "which angles need a quadrant check. Third, handle circular and equatorial orbits.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["The orbit plane: i and Ω", "Inside the plane: ω and ν", "From r and v to the elements",
                        "From the elements back to r and v", "When angles vanish", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l1_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.25)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.2, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.5, 0])

        def ell(c, a=1.5, e=0.55, col=GREY_B):
            nus = np.linspace(0, 2 * np.pi, 121)
            p = a * (1 - e * e)
            f = c + np.array([a * e, 0, 0])
            pts = [f + p / (1 + e * np.cos(t)) * np.array([np.cos(t), np.sin(t), 0]) for t in nus]
            return polyline(pts, col, 5), f
        # 1: flat orbit, h out of the screen
        o1, f1 = ell(mid(0))
        g = VGroup(o1, Dot(f1, radius=0.14, color=HC), hsym(mid(0) + np.array([-1.0, 1.0, 0])),
                   MathTex(r"\mathbf h", font_size=MS, color=HC).move_to(mid(0) + np.array([-1.55, 1.0, 0])))
        out.append(VGroup(g, cap(0, Text("h constant: a flat orbit", font_size=TS))))
        # 2: energy sets a
        o2, f2 = ell(mid(1))
        c2 = mid(1)
        aline = Line(c2, c2 + np.array([1.5, 0, 0]), color=YELLOW, stroke_width=6)
        g = VGroup(o2, Dot(f2, radius=0.14, color=HC), aline,
                   MathTex("a", font_size=MS, color=YELLOW).next_to(aline, UP, buff=0.12).shift(0.2 * LEFT))
        out.append(VGroup(g, cap(1, MathTex(r"\varepsilon = -\mu/(2a)", font_size=MS))))
        # 3: e to periapsis, conic
        o3, f3 = ell(mid(2))
        peri = mid(2) + np.array([1.5, 0, 0])
        g = VGroup(o3, Dot(f3, radius=0.14, color=HC), arrow2(f3, peri + np.array([0.55, 0, 0]), EC, 6, 0.2),
                   MathTex(r"\mathbf e", font_size=MS, color=EC).move_to(peri + np.array([0.3, 0.45, 0])))
        out.append(VGroup(g, cap(2, MathTex(r"r = \frac{p}{1 + e\cos\nu}", font_size=MS))))
        return out

    # ==================================================================
    # 1 · The orbit plane: i and Omega
    # ==================================================================
    def ch_plane(self):
        hd = self.heading("1 · The orbit plane: i and Ω")
        v = self.setup_view()
        earth, disc = self.earth(), self.eq_disc()
        axes = self.axes_n()
        info = VGroup(Text("frame N, at the Earth's centre", font_size=TS),
                      MathTex(r"\hat{\mathbf x} \to \text{vernal equinox}", font_size=MS, color=GREYN),
                      MathTex(r"\hat{\mathbf z} \to \text{north pole}", font_size=MS, color=GREYN)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to([RX, 1.3, 0])
        self.fitw(info, RBOX[1] - RBOX[0] - 0.2)
        txt = ("Start with a picture. The equator defines a plane, and the frame N sits in it. Its x axis points to the "
               "vernal equinox, and its z axis to the north pole.")
        with self.S(txt, cite="Vallado §3.3.2, p. 151") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(earth), FadeIn(disc)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(axes[0]), FadeIn(axes[2]), FadeIn(axes[4]), FadeIn(axes[1]), FadeIn(axes[3]),
                      FadeIn(info[0]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(info[1]), Indicate(axes[1], color=WHITE), run_time=1.2)
            self.play(FadeIn(info[2]), Indicate(axes[5], color=WHITE), run_time=1.2)

        it = ValueTracker(0.0)
        Ot = ValueTracker(EX["Om"])
        ilo = ValueTracker(1.0)                   # the i label goes in chapter 2: the satellite then sits there
        orb = always_redraw(lambda: self.orbit3(EX["a"], EX["e"], it.get_value(), Ot.get_value(), EX["w"]))

        def hvec():
            hdir = np.array([np.sin(it.get_value() * D2R) * np.sin(Ot.get_value() * D2R),
                             -np.sin(it.get_value() * D2R) * np.cos(Ot.get_value() * D2R), np.cos(it.get_value() * D2R)])
            tip = 17500 * hdir
            g = VGroup(vec3(v, tip, HC, 7, 0.24), lab3(v, r"\mathbf h", tip, HC, (-0.3, 0.15)))
            return g
        hv = always_redraw(hvec)

        def iarc():
            hdir = np.array([np.sin(it.get_value() * D2R) * np.sin(Ot.get_value() * D2R),
                             -np.sin(it.get_value() * D2R) * np.cos(Ot.get_value() * D2R), np.cos(it.get_value() * D2R)])
            k = np.cross([0, 0, 1], hdir)
            if np.linalg.norm(k) < 1e-6:
                return VGroup()
            g = arc3(v, unit(k), [0, 0, 1], it.get_value() * D2R, 13000, HC, 6)
            mid_ = 13000 * unit(rot_about(unit(k), [0, 0, 1], it.get_value() * D2R / 2))
            if ilo.get_value() > 0.5:
                g.add(lab3(v, "i", mid_, HC, (-0.25, 0.25)))
            return g
        f_i = VGroup(MathTex(r"\cos i = \frac{h_z}{h}", font_size=MT, color=HC),
                     MathTex(r"0^\circ \le i \le 180^\circ", font_size=MS, color=HC)
                     ).arrange(DOWN, buff=0.3).move_to([RX, 1.75, 0])
        txt = ("Now add the orbit. It lies in its own plane, tilted against the equator. The inclination, i, is the "
               "angle from z to the angular momentum h. It runs from zero to one hundred eighty degrees.")
        with self.S(txt, cite="Vallado §2.4.1, p. 99, Eq. (2-82)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(info), FadeIn(orb), run_time=1.2)
            self.at(t, T[1][0])
            self.play(it.animate.set_value(EX["i"]), run_time=2.2)
            self.at(t, T[2][0])
            self.play(FadeIn(hv), run_time=1.0)
            ia = always_redraw(iarc)          # created now: an always_redraw that starts empty keeps placeholder types
            self.add(ia)
            self.play(Write(f_i[0]), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(f_i[1]), run_time=1.0)

        def nvec():
            ndir = np.array([np.cos(Ot.get_value() * D2R), np.sin(Ot.get_value() * D2R), 0.0])
            sc = np.sin(it.get_value() * D2R)
            tip = 15500 * ndir * max(sc, 1e-3) / np.sin(EX["i"] * D2R) if sc < np.sin(EX["i"] * D2R) else 15500 * ndir
            if np.linalg.norm(tip) < 1.3 * R_E:
                return VGroup()
            return VGroup(vec3(v, tip, NC, 7, 0.24), lab3(v, r"\mathbf n", tip, NC, (0.0, -0.38)))
        nv = always_redraw(nvec)
        node_p = orbit_pts(EX["a"], EX["e"], EX["i"], EX["Om"], EX["w"], nus=np.array([-EX["w"] * D2R]))[0]
        vdir = unit(np.cross(H_EX, node_p))
        nd = Dot(v.p(node_p), radius=0.11, color=WHITE)
        nmov = arrow2(v.p(node_p), v.p(node_p + 6000 * vdir), VC, 6, 0.2)
        nlab = Text("ascending node", font_size=TS).move_to(v.p(node_p) + np.array([1.25, -1.15, 0]))
        f_n = MathTex(r"\mathbf n = \hat{\mathbf z} \times \mathbf h", font_size=MT, color=NC).move_to([RX, 0.35, 0])
        txt = ("The orbit crosses the equator twice. At the ascending node, the satellite goes north. The node vector n "
               "equals z cross h, and it points to that node.")
        with self.S(txt, cite="Vallado §2.4.1, p. 99, Eq. (2-83)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(nd), run_time=0.8)
            self.at(t, T[1][0])
            self.play(GrowArrow(nmov), FadeIn(nlab), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(nv), Write(f_n), run_time=1.5)

        def Oarc():
            g = arc3(v, [0, 0, 1], [1, 0, 0], Ot.get_value() * D2R, 11500, NC, 6)
            mid_ = 11500 * np.array([np.cos(Ot.get_value() * D2R / 2), np.sin(Ot.get_value() * D2R / 2), 0])
            g.add(lab3(v, r"\Omega", mid_, NC, (0.0, -0.38)))
            return g
        Oa = always_redraw(Oarc)
        f_O = VGroup(MathTex(r"\cos\Omega = \frac{n_x}{n}", font_size=MT, color=NC),
                     MathTex(r"\text{eastward},\ 0^\circ \dots 360^\circ", font_size=MS, color=NC)
                     ).arrange(DOWN, buff=0.3).move_to([RX, -1.0, 0])
        txt = ("Capital Omega, the right ascension of the ascending node, is the angle from x to n. It is measured "
               "eastward in the equator, from zero to three hundred sixty degrees.")
        with self.S(txt, cite="Vallado §2.4.1, p. 99, Eq. (2-84)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(nlab), FadeOut(nmov), FadeOut(nd), run_time=0.6)
            self.add(Oa)
            self.play(Write(f_O[0]), Indicate(axes[1], color=WHITE), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(f_O[1]), run_time=1.0)

        txt = "In plain words, i tilts the plane, and capital Omega swings it around the pole."
        with self.S(txt, cite="Vallado §2.4.1, pp. 96, 99, Fig. 2-16", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(it.animate.set_value(70), run_time=1.0)
            self.play(it.animate.set_value(EX["i"]), run_time=1.0)
            self.play(Ot.animate.set_value(75), run_time=1.2)
            self.play(Ot.animate.set_value(EX["Om"]), run_time=1.0)

        q = MathTex(r"i = 120^\circ:\ \text{which way?}", font_size=MT, color=YELLOW).move_to([RX, -2.6, 0])
        with self.S("Time for a quick check. An orbit has an inclination of one hundred twenty degrees. Which way "
                    "does it fly?", tone="question") as t:
            self.play(FadeOut(f_i[1]), FadeIn(q), run_time=1.0)
        self.wait(QPAUSE)

        nodeO = np.array([np.cos(EX["Om"] * D2R), np.sin(EX["Om"] * D2R), 0.0])

        def node_arrows():
            npos = EX["a"] * (1 - EX["e"] ** 2) / (1 + EX["e"] * np.cos(-EX["w"] * D2R)) * nodeO
            inc = it.get_value() * D2R
            hdir = np.array([np.sin(inc) * np.sin(EX["Om"] * D2R), -np.sin(inc) * np.cos(EX["Om"] * D2R), np.cos(inc)])
            sv = unit(np.cross(hdir, nodeO))
            east = unit(np.cross([0, 0, 1], nodeO))
            g = VGroup(Dot(v.p(npos), radius=0.11, color=WHITE),
                       arrow2(v.p(npos), v.p(npos + 7000 * east), GREYN, 6, 0.2),
                       arrow2(v.p(npos), v.p(npos + 7000 * sv), VC, 6, 0.2))
            return g
        na = always_redraw(node_arrows)
        tags = VGroup(VGroup(arrow2(ORIGIN, 0.7 * RIGHT, GREYN, 6, 0.2), Text("Earth turns", font_size=TS, color=GREYN)
                             ).arrange(RIGHT, buff=0.15),
                      VGroup(arrow2(ORIGIN, 0.7 * RIGHT, VC, 6, 0.2), Text("satellite", font_size=TS, color=VC)
                             ).arrange(RIGHT, buff=0.15)).arrange(RIGHT, buff=0.6).move_to([RX, -2.75, 0])
        ans = VGroup(MathTex(r"i > 90^\circ:\ \text{retrograde}", font_size=MS, color=VC),
                     MathTex(r"i < 90^\circ:\ \text{with the Earth}", font_size=MS, color=GREYN),
                     MathTex(r"i = 90^\circ:\ \text{polar}", font_size=MS, color=GREYN)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.22).move_to([RX, -1.25, 0])
        txt = ("Against the Earth's rotation. Above ninety degrees, an orbit is retrograde. Below ninety degrees, it "
               "travels with the Earth. A polar orbit, at ninety degrees, passes over both poles.")
        with self.S(txt, cite="Vallado §2.4.1, p. 99") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(q), FadeOut(f_O[1]), FadeOut(f_n), f_O[0].animate.move_to([RX, 0.35, 0]),
                      FadeOut(hv), FadeOut(ia), FadeIn(na), run_time=0.8)
            self.play(it.animate.set_value(120), run_time=2.0)
            self.play(FadeIn(tags), run_time=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(ans[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(ans[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(ans[2]), run_time=1.0)
            with self.key_after(t, "Two angles fix the plane. The inclination tilts it, and capital Omega turns it.",
                                cite="Vallado §2.4.1, p. 99") as t2:
                self.seq(t2, [([FadeOut(tags), FadeOut(na), FadeOut(ans), it.animate.set_value(EX["i"])], 1.8),
                              ([FadeIn(hv), FadeIn(ia)], 0.6),
                              (Circumscribe(VGroup(f_i[0], f_O[0]), color=YELLOW, stroke_width=5, buff=0.15), 1.5)])
        self.plane = dict(orb=orb, hv=hv, ia=ia, nv=nv, Oa=Oa, it=it, Ot=Ot, ilo=ilo, iarc=iarc, earth=earth, disc=disc, axes=axes)

    # ==================================================================
    # 2 · Inside the plane: omega and nu
    # ==================================================================
    def ch_inplane(self):
        hd = self.heading("2 · Inside the plane: ω and ν")
        v = self.V
        P = self.plane
        for k in ("orb", "hv", "ia", "nv", "Oa"):
            P[k].clear_updaters()
        Ahat = A_EX
        pdir, qdir, wdir = Ahat
        ndir = unit(N_EX)
        e_tip = (R_E + 20000 * EX["e"]) * pdir
        peri = EX["a"] * (1 - EX["e"]) * pdir
        ev = VGroup(vec3(v, e_tip, EC, 7, 0.24), lab3(v, r"\mathbf e", e_tip, EC, (0.32, 0.12)))
        pdot = Dot(v.p(peri), radius=0.1, color=EC)
        warc = arc3(v, wdir, ndir, EX["w"] * D2R, 12500, EC, 7)
        wl = lab3(v, r"\omega", 14300 * unit(rot_about(wdir, ndir, EX["w"] * D2R / 2)), EC, (0.0, 0.0), size=MT)
        f_w = VGroup(MathTex(r"\cos\omega = \frac{\mathbf n \cdot \mathbf e}{n\,e}", font_size=MT, color=EC),
                     Text("from n to e, with the motion", font_size=TS, color=EC)
                     ).arrange(DOWN, buff=0.3).move_to([RX, 1.2, 0])
        keep = [P["earth"], P["disc"], P["axes"], P["orb"], P["hv"], P["nv"], P["ia"], P["Oa"]]
        txt = ("Inside the plane, two more angles. The eccentricity vector e points to periapsis. The argument of "
               "periapsis, small omega, is the angle from n to e, measured in the direction of motion.")
        with self.S(txt, cite="Vallado §2.4.1, pp. 98, 100, Eq. (2-85)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd)], keep=keep, rt=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(ev[0]), FadeIn(ev[1]), FadeIn(pdot), run_time=1.3)
            self.at(t, T[2][0])
            self.play(Create(warc), FadeIn(wl), run_time=1.5)
            self.play(Write(f_w), run_time=1.5)

        nut = ValueTracker(EX["nu"])
        NU_R = 13500                               # nu arc outside the orbit: readable, clear of the Earth disc

        def sat():
            nu = nut.get_value() * D2R
            rr = EX["a"] * (1 - EX["e"] ** 2) / (1 + EX["e"] * np.cos(nu))
            pos = rr * (np.cos(nu) * pdir + np.sin(nu) * qdir)
            g = VGroup(vec3(v, pos, RC, 6, 0.22), Dot(v.p(pos), radius=0.12, color=WHITE))
            arc = arc3(v, wdir, pdir, nu % (2 * np.pi), NU_R, RC, 7)
            g.add(arc)
            mid_ = (NU_R + 1900) * unit(rot_about(wdir, pdir, 0.35 * (nu % (2 * np.pi))))   # clear of the z label
            g.add(lab3(v, r"\nu", mid_, RC, (0.0, 0.0), size=MT))
            g.add(lab3(v, r"\mathbf r", pos, RC, (-0.38, 0.12)))
            return g
        sg = always_redraw(sat)
        f_nu = MathTex(r"\cos\nu = \frac{\mathbf e \cdot \mathbf r}{e\,r}", font_size=MT, color=RC).move_to([RX, -1.0, 0])
        txt = ("Then the satellite itself. The true anomaly, nu, is the angle from e to r. Add the size and the shape, "
               "and you have all six elements.")
        with self.S(txt, cite="Vallado §2.4.1, pp. 96, 100, Fig. 2-16, Eq. (2-86)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(sg), P["ia"][-1].animate.set_opacity(0.0), run_time=1.2)   # the i label leaves room for r
            P["ilo"].set_value(0.0)
            P["ia"].become(P["iarc"]())
            self.at(t, T[1][0])
            self.play(Write(f_nu), run_time=1.5)

        txt = ("In plain words, two angles place the plane. Small omega turns the ellipse inside it. And nu moves the "
               "satellite along it.")
        with self.S(txt, cite="Vallado §2.4.1, pp. 96, 99–100, Fig. 2-16", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(Indicate(VGroup(P["ia"], P["Oa"]), color=WHITE, scale_factor=1.06), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Indicate(VGroup(warc, wl), color=WHITE, scale_factor=1.1), run_time=1.5)
            self.at(t, T[2][0])
            self.play(nut.animate.set_value(EX["nu"] - 40), run_time=1.5)
            self.play(nut.animate.set_value(EX["nu"]), run_time=1.2)

        # six versus six
        def el_rows(nu_val=None):
            vals = [(r"a", f"{EX['a']:,.0f}".replace(",", r"\,") + r"\ \mathrm{km}", RC),
                    (r"e", f"{EX['e']:.2f}", EC), (r"i", f"{EX['i']:.1f}^\\circ", HC),
                    (r"\Omega", f"{EX['Om']:.1f}^\\circ", NC), (r"\omega", f"{EX['w']:.1f}^\\circ", EC)]
            out = VGroup(*[MathTex(rf"{s} = {val}", font_size=MS, color=c) for s, val, c in vals])
            return out
        rows = el_rows()
        hdr_e = Text("elements", font_size=TS, color=GREY_B)
        hdr_s = Text("state", font_size=TS, color=GREY_B)
        x_el, x_st = RBOX[0] + 0.25, RBOX[0] + 3.85
        y0 = 1.75
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.22).next_to([x_el, y0, 0], DOWN, buff=0, aligned_edge=LEFT)
        rows.align_to([x_el, 0, 0], LEFT)
        hdr_e.move_to([x_el, y0 + 0.4, 0], aligned_edge=LEFT)
        hdr_s.move_to([x_st, y0 + 0.4, 0], aligned_edge=LEFT)

        def nu_row():
            m = MathTex(r"\nu = " + sgn(nut.get_value() % 360, 1).replace(r"\phantom{-}", "") + r"^\circ",
                        font_size=MS, color=RC)
            m.next_to(rows[-1], DOWN, buff=0.22, aligned_edge=LEFT)
            return m
        nur = always_redraw(nu_row)
        rowh = rows[0].height

        def st_rows():
            nu = nut.get_value() * D2R
            r_, v_, _, _ = coe2rv(EX["a"], EX["e"], EX["i"] * D2R, EX["Om"] * D2R, EX["w"] * D2R, nu)
            g = VGroup()
            names = [r"r_x", r"r_y", r"r_z", r"v_x", r"v_y", r"v_z"]
            vals = list(r_ / 1e3) + list(v_)
            for k, (nm, val) in enumerate(zip(names, vals)):
                m = MathTex(nm + r" = " + sgn(val, 1), font_size=MS, color=RC if k < 3 else VC)
                g.add(m)
            g.arrange(DOWN, aligned_edge=LEFT, buff=0.22)
            g.next_to([x_st, y0, 0], DOWN, buff=0, aligned_edge=LEFT)
            return g
        st = always_redraw(st_rows)
        units = MathTex(r"10^3\,\mathrm{km},\ \mathrm{km/s}", font_size=MS, color=GREY_B)
        q = Text("Which ones change?", font_size=TX, color=YELLOW)
        with self.S("Before I show it. The satellite flies along its orbit. Which of the six numbers change?",
                    tone="question") as t:
            self.play(FadeOut(f_w), FadeOut(f_nu), run_time=0.6)
            self.play(FadeIn(hdr_e), FadeIn(rows), FadeIn(nur), run_time=1.0)
            q.next_to(nur, DOWN, buff=0.4).align_to(rows, LEFT)
            self.play(FadeIn(q), run_time=0.6)
        self.wait(PAUSE)

        txt = ("Only nu. Without perturbations, the other five stay fixed. The state vector is different. Its numbers "
               "change a lot during every orbit.")
        with self.S(txt, cite="Vallado §2.3.1, p. 80; §9.2, p. 615") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(q), run_time=0.4)
            self.play(nut.animate.set_value(EX["nu"] + 120), run_time=max(1.5, T[1][1] - (self.renderer.time - t.start)),
                      rate_func=linear)
            self.at(t, T[2][0])
            units.next_to(VGroup(rows, nur, st), DOWN, buff=0.45).align_to([x_st - 0.2, 0, 0], LEFT)
            self.fitw(units, RBOX[1] - x_st + 0.15)
            self.play(FadeIn(hdr_s), FadeIn(st), FadeIn(units), run_time=1.0)
            self.play(nut.animate.set_value(EX["nu"] + 360), run_time=max(1.5, t.remaining - 0.4), rate_func=linear)
            with self.key_after(t, "Five elements describe the orbit. Only nu tells you where the satellite is.",
                                cite="Vallado §2.3.1, p. 80") as t2:
                self.seq(t2, [(Indicate(rows, color=WHITE, scale_factor=1.04), 1.4),
                              (Circumscribe(nur, color=YELLOW, stroke_width=5, buff=0.1), 1.2)])
        nut.set_value(EX["nu"])

    # ==================================================================
    # 3 · From r and v to the elements
    # ==================================================================
    def ch_rv2coe(self):
        hd = self.heading("3 · From r and v to the elements")
        v = self.V
        earth, disc, axes = self.earth(), self.eq_disc(), self.axes_n()
        orb = self.orbit3(EX["a"], EX["e"], EX["i"], EX["Om"], EX["w"], color=GREY_B, sw=4, fill=False)
        for m in orb.get_family():
            if isinstance(m, VMobject):
                m.set_stroke(opacity=min(0.6, float(np.max(m.get_stroke_opacities())) if len(m.points) else 0.6))
        pos = _r
        rv = VGroup(vec3(v, pos, RC, 6, 0.22), Dot(v.p(pos), radius=0.12, color=WHITE),
                    lab3(v, r"\mathbf r", pos, RC, (-0.3, 0.3)))
        vtip = v.p(pos + 1300 * _v)
        vv = VGroup(arrow2(v.p(pos), vtip, VC, 6, 0.22),
                    MathTex(r"\mathbf v", font_size=MS, color=VC).move_to(vtip + np.array([-0.3, -0.15, 0])))
        nums = VGroup(VGroup(MathTex(r"\mathbf r =", font_size=MS, color=RC), colv(R_SHOW, 0, MS, RC),
                             MathTex(r"\mathrm{km}", font_size=MS, color=RC)).arrange(RIGHT, buff=0.15),
                      VGroup(MathTex(r"\mathbf v =", font_size=MS, color=VC), colv(V_SHOW, 4, MS, VC),
                             MathTex(r"\mathrm{km/s}", font_size=MS, color=VC)).arrange(RIGHT, buff=0.15)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to([RX, 0.0, 0])
        self.fitw(nums, RBOX[1] - RBOX[0] - 0.2)
        txt = ("Now the real task. Observations of a satellite usually reduce to a position and a velocity. From these "
               "two vectors, you want the six elements.")
        with self.S(txt, cite="Vallado §2.5, p. 112") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(earth), FadeIn(disc), FadeIn(axes), FadeIn(orb)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(rv), FadeIn(vv), run_time=1.2)
            self.play(FadeIn(nums), run_time=1.2)

        h_tip = 17500 * unit(H_EX)
        n_tip = 15500 * unit(N_EX)
        e_tip = (R_E + 20000 * EX["e"]) * unit(E_EX)
        hv = VGroup(vec3(v, h_tip, HC, 7, 0.24), lab3(v, r"\mathbf h", h_tip, HC, (-0.3, -0.25)))
        nv = VGroup(vec3(v, n_tip, NC, 7, 0.24), lab3(v, r"\mathbf n", n_tip, NC, (0.0, -0.38)))
        ev = VGroup(vec3(v, e_tip, EC, 7, 0.24), lab3(v, r"\mathbf e", e_tip, EC, (0.32, 0.12)))
        fh = VGroup(MathTex(r"\mathbf h = \mathbf r \times \mathbf v", font_size=MT, color=HC),
                    MathTex(r"\mathbf n = \hat{\mathbf z} \times \mathbf h", font_size=MT, color=NC),
                    MathTex(r"\mathbf e\ \text{(lesson 1)}", font_size=MT, color=EC)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to([RX, 0.0, 0])
        txt = "First, build three helper vectors. h is r cross v. The node vector n is z cross h. And e comes from lesson one."
        with self.S(txt, cite="Vallado §2.5, pp. 112–113, Algorithm 9") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(nums), run_time=0.6)
            for k, (vec_, f_) in enumerate(((hv, fh[0]), (nv, fh[1]), (ev, fh[2]))):
                self.at(t, T[k + 1][0])
                self.play(GrowArrow(vec_[0]), FadeIn(vec_[1]), FadeIn(f_), run_time=1.2)

        fl = VGroup(MathTex(r"a = -\frac{\mu}{2\varepsilon}", font_size=MS),
                    MathTex(r"e = |\mathbf e|", font_size=MS, color=EC),
                    MathTex(r"\cos i = \frac{h_z}{h}", font_size=MS, color=HC),
                    MathTex(r"\cos\Omega = \frac{n_x}{n}", font_size=MS, color=NC),
                    MathTex(r"\cos\omega = \frac{\mathbf n\cdot\mathbf e}{n\,e}", font_size=MS, color=EC),
                    MathTex(r"\cos\nu = \frac{\mathbf e\cdot\mathbf r}{e\,r}", font_size=MS, color=RC))
        fl.arrange(DOWN, aligned_edge=LEFT, buff=0.16)
        if fl.height > CY1 - CY0 - 0.2:
            fl.scale_to_fit_height(CY1 - CY0 - 0.2)
            self.mark_small(fl)
        fl.move_to([RBOX[0] + 0.3, center_of(CBOX)[1], 0], aligned_edge=LEFT)
        txt = ("Then each element takes one line. The energy gives the semi-major axis. Each angle is the arc cosine of a dot product, "
               "between two vectors you already have.")
        with self.S(txt, cite="Vallado §2.5, p. 114, Algorithm 9; §2.4.1, pp. 99–100, Eqs. (2-82), (2-84)–(2-86)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(fh), run_time=0.6)
            self.at(t, T[1][0])
            self.play(FadeIn(fl[0]), FadeIn(fl[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(LaggedStart(*[FadeIn(f_, shift=0.15 * RIGHT) for f_ in fl[2:]], lag_ratio=0.45), run_time=2.4)

        txt = ("In plain words, h fixes the plane, n marks the node, and e marks periapsis. Each angle uses one or two "
               "of these arrows.")
        with self.S(txt, cite="Vallado §2.4.1, pp. 96, 99–100, Fig. 2-16", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(Indicate(hv, color=WHITE, scale_factor=1.08), run_time=1.0)
            self.play(Indicate(nv, color=WHITE, scale_factor=1.08), run_time=1.0)
            self.play(Indicate(ev, color=WHITE, scale_factor=1.08), run_time=1.0)
            self.at(t, T[1][0])
            self.play(Circumscribe(fl[2:], color=YELLOW, stroke_width=5, buff=0.1), run_time=1.5)

        res_txt = [f"{EL_SHOW['a']:,.0f}".replace(",", r"\,") + r"\ \mathrm{km}", f"{EL_SHOW['e']:.3f}",
                   f"{EL_SHOW['i']:.1f}^\\circ", f"{EL_SHOW['Om']:.1f}^\\circ", f"{EL_SHOW['w']:.1f}^\\circ",
                   f"{EL_SHOW['nu']:.1f}^\\circ"]
        names = ["a", "e", "i", r"\Omega", r"\omega", r"\nu"]
        cols = [WHITE, EC, HC, NC, EC, RC]
        xres = fl.get_right()[0] + 0.35
        res = VGroup(*[MathTex(rf"\Rightarrow {nm} = {rt}", font_size=MS, color=c) for nm, rt, c in zip(names, res_txt, cols)])
        for r_, f_ in zip(res, fl):
            r_.move_to([0, f_.get_center()[1], 0]).align_to([xres, 0, 0], LEFT)
        if res.get_right()[0] > CX1 - 0.05:
            for r_ in res:
                r_.scale((CX1 - 0.05 - xres) / max(rr.width for rr in res), about_edge=LEFT)
            self.mark_small(res)
        txt = ("Let's compute it for our example. Out come round numbers. The semi-major axis is fifteen thousand "
               "kilometers, e is zero point four, and the inclination is fifty degrees.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(VGroup(earth, disc, axes, orb, rv, vv, hv, nv, ev)), fl.animate.shift(
                (CX0 + 0.3 - fl.get_left()[0]) * RIGHT), run_time=1.0)
            for r_, f_ in zip(res, fl):
                r_.move_to([0, f_.get_center()[1], 0]).align_to([fl.get_right()[0] + 0.6, 0, 0], LEFT)
            self.play(LaggedStart(*[FadeIn(r_, shift=0.2 * RIGHT) for r_ in res], lag_ratio=0.3), run_time=2.4)
            self.at(t, T[2][0])
            self.play(Indicate(res[0], color=WHITE), run_time=1.0)
            self.play(Indicate(res[1], color=EC), run_time=1.0)
            self.play(Indicate(res[2], color=HC), run_time=1.0)

        # the trap: arc cosine covers half a turn (face-on view of the orbit plane)
        S_ = 2.6 / EX["a"]
        F0 = np.array([LX + 0.9, -0.35, 0.0])

        def pl(nu, rr=None):
            rr = EX["a"] * (1 - EX["e"] ** 2) / (1 + EX["e"] * np.cos(nu)) if rr is None else rr
            return F0 + S_ * rr * np.array([np.cos(nu), np.sin(nu), 0])
        ell = polyline([pl(t_) for t_ in np.linspace(0, 2 * np.pi, 181)], GREY_B, 5)
        e_d = Circle(radius=S_ * R_E, color=HC, stroke_width=4, fill_color=EARTH, fill_opacity=1).move_to(F0)
        e_d.audit_ok = True
        apse = dashed(pl(np.pi) + 0.2 * LEFT, pl(0) + 0.3 * RIGHT, EC)
        eax = arrow2(F0 + S_ * R_E * RIGHT, F0 + S_ * (R_E + 20000 * EX["e"]) * RIGHT, EC, 6, 0.2)
        el_ = MathTex(r"\mathbf e", font_size=MS, color=EC).next_to(eax.get_end(), UP, buff=0.12)
        nu1 = EX["nu"] * D2R
        sat1 = VGroup(arrow2(F0 + S_ * R_E * np.array([np.cos(nu1), np.sin(nu1), 0]), pl(nu1), RC, 6, 0.22),
                      Dot(pl(nu1), radius=0.12, color=WHITE))
        RA1, RA2 = S_ * (R_E + 0.68 * (EX["a"] * (1 - EX["e"]) - R_E)), S_ * (R_E + 0.3 * (EX["a"] * (1 - EX["e"]) - R_E))
        a1 = Arc(radius=RA1, start_angle=0, angle=nu1, arc_center=F0, color=RC, stroke_width=6)
        a1l = MathTex(r"80^\circ", font_size=MS, color=RC).move_to(F0 + 2.15 * np.array([np.cos(nu1 / 2), np.sin(nu1 / 2), 0]))
        rng = VGroup(MathTex(r"\arccos:\ 0^\circ \dots 180^\circ", font_size=MS),
                     MathTex(r"i:\ 0^\circ \dots 180^\circ\ \checkmark", font_size=MS, color=HC),
                     MathTex(r"\Omega,\ \omega,\ \nu:\ 0^\circ \dots 360^\circ", font_size=MS, color=YELLOW)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to([RX + 0.2, 1.3, 0])
        txt = ("Here is the trap. Arc cosine only returns angles from zero to one hundred eighty degrees. For i, that is "
               "enough. The other three angles can go all the way around.")
        with self.S(txt, cite="Vallado §2.4.1, pp. 99–100") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(e_d), Create(ell), FadeIn(apse), GrowArrow(eax), FadeIn(el_), FadeIn(sat1)],
                      keep=[hd], rt=1.2)
            self.play(Create(a1), FadeIn(a1l), FadeIn(rng[0]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(rng[1]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(rng[2]), run_time=1.0)

        q = MathTex(r"\cos\nu = \cos 80^\circ:\ \nu = \,?", font_size=MT, color=YELLOW).move_to([RX + 0.2, -1.0, 0])
        with self.S("Time for a quick check. Arc cosine says nu is eighty degrees. Which other angle has the same "
                    "cosine?", tone="question") as t:
            self.play(FadeIn(q), run_time=1.0)
        self.wait(QPAUSE)

        nu2 = 280 * D2R
        ghost = VGroup(dashed(F0 + S_ * R_E * np.array([np.cos(nu2), np.sin(nu2), 0]), pl(nu2), RC, 5),
                       Circle(radius=0.12, color=WHITE, stroke_width=5).move_to(pl(nu2)))
        ghost[1].audit_ok = True
        a2 = Arc(radius=RA2, start_angle=0, angle=nu2, arc_center=F0, color=YELLOW, stroke_width=6)
        a2l = MathTex(r"280^\circ", font_size=MS, color=YELLOW).move_to(F0 + 1.95 * np.array([np.cos(2.44), np.sin(2.44), 0]))
        same = Text("same cosine, same distance", font_size=TS, color=YELLOW).move_to([RX + 0.2, -1.9, 0])
        test = Text("one sign test each: your exercise", font_size=TS).move_to([RX, -2.6, 0])
        self.fitw(test, RBOX[1] - RBOX[0] - 0.1)
        txt = ("Two hundred eighty degrees. It is the mirror image across the line to periapsis, at the same distance. "
               "For each of these three angles, one sign test tells the two apart. Finding those tests is your exercise.")
        with self.S(txt, cite="Vallado §2.4.1, p. 100; §2.5, p. 114, Algorithm 9") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(ghost), Create(a2), FadeIn(a2l), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(same), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(test), run_time=1.0)
            with self.key_after(t, "Arc cosine is enough for i. Capital Omega, omega and nu each need a quadrant check.",
                                cite="Vallado §2.4.1, pp. 99–100; §2.5, p. 114, Algorithm 9") as t2:
                self.seq(t2, [(Circumscribe(rng[2], color=YELLOW, stroke_width=5, buff=0.12), 1.6)])

    # ==================================================================
    # 4 · From the elements back to r and v
    # ==================================================================
    def ch_coe2rv(self):
        hd = self.heading("4 · From the elements back to r and v")
        S_ = 2.55 / EX["a"]
        F0 = np.array([LX + 1.0, -0.45, 0.0])
        p_ = EX["a"] * (1 - EX["e"] ** 2)

        def pl(nu):
            rr = p_ / (1 + EX["e"] * np.cos(nu))
            return F0 + S_ * rr * np.array([np.cos(nu), np.sin(nu), 0])
        ell = polyline([pl(t_) for t_ in np.linspace(0, 2 * np.pi, 181)], GREY_B, 5)
        e_d = Circle(radius=S_ * R_E, color=HC, stroke_width=4, fill_color=EARTH, fill_opacity=1).move_to(F0)
        e_d.audit_ok = True
        L = 2.75
        pax = arrow2(F0 + S_ * R_E * RIGHT, F0 + L * RIGHT, EC, 6, 0.22)
        qax = arrow2(F0 + S_ * R_E * UP, F0 + 1.75 * UP, EC, 6, 0.22)
        pl_ = MathTex(r"\hat{\mathbf p}", font_size=MS, color=EC).next_to(pax.get_end(), DOWN, buff=0.15)
        ql_ = MathTex(r"\hat{\mathbf q}", font_size=MS, color=EC).next_to(qax.get_end(), LEFT, buff=0.15)
        wsym = hsym(F0 + np.array([-1.05, 1.0, 0]))
        wl_ = MathTex(r"\hat{\mathbf w}", font_size=MS, color=HC).next_to(wsym, LEFT, buff=0.12)
        mv = arrow2(pl(200 * D2R), pl(225 * D2R), GREY_B, 5, 0.2)
        info = VGroup(Text("perifocal frame", font_size=TX),
                      MathTex(r"\hat{\mathbf p} \to \text{periapsis}", font_size=MS, color=EC),
                      MathTex(r"\hat{\mathbf w} \parallel \mathbf h", font_size=MS, color=HC),
                      MathTex(r"\hat{\mathbf q} = \hat{\mathbf w} \times \hat{\mathbf p}", font_size=MS, color=EC)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to([RX, 0.6, 0])
        txt = ("Now the way back. Start in a frame that lies in the orbit plane, PQW. p points to periapsis, w points along h, and q lies "
               "ninety degrees ahead, in the direction of motion.")
        with self.S(txt, cite="Vallado §3.3.3, p. 155") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(e_d), Create(ell), FadeIn(mv)], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(info[0]), run_time=0.6)
            self.at(t, T[2][0])
            self.play(GrowArrow(pax), FadeIn(pl_), FadeIn(info[1]), run_time=1.2)
            self.play(FadeIn(wsym), FadeIn(wl_), FadeIn(info[2]), run_time=1.2)
            self.play(GrowArrow(qax), FadeIn(ql_), FadeIn(info[3]), run_time=1.2)

        nut = ValueTracker(EX["nu"])
        VS = 0.22                                  # scene units per km/s

        def sat():
            nu = nut.get_value() * D2R
            pos = pl(nu)
            vP = np.sqrt(MU / p_) * np.array([-np.sin(nu), EX["e"] + np.cos(nu), 0])
            g = VGroup(arrow2(F0 + S_ * R_E * np.array([np.cos(nu), np.sin(nu), 0]), pos, RC, 6, 0.22),
                       arrow2(pos, pos + VS * vP, VC, 6, 0.22), Dot(pos, radius=0.12, color=WHITE),
                       MathTex(r"\mathbf v", font_size=MS, color=VC).move_to(pos + VS * vP + np.array([-0.25, 0.25, 0])))
            for m in g:
                m.audit_ok = True
            return g
        sg = always_redraw(sat)
        frm = VGroup(MathTex(r"\mathbf r_P = \frac{p}{1+e\cos\nu}\begin{bmatrix}\cos\nu\\ \sin\nu\\ 0\end{bmatrix}",
                             font_size=MS, color=RC),
                     MathTex(r"\mathbf v_P = \sqrt{\frac{\mu}{p}}\begin{bmatrix}-\sin\nu\\ e+\cos\nu\\ 0\end{bmatrix}",
                             font_size=MS, color=VC),
                     MathTex(r"p = a(1-e^2)", font_size=MS)).arrange(DOWN, buff=0.3)
        if frm.height > CY1 - CY0 - 0.2:
            frm.scale_to_fit_height(CY1 - CY0 - 0.2)
            self.mark_small(frm)
        frm.move_to([RX + 0.1, center_of(CBOX)[1], 0])
        txt = ("In this frame, the state is simple. r is the conic radius, times cosine nu and sine nu. The velocity "
               "carries the square root of mu over p. Both third components are zero.")
        with self.S(txt, cite="Vallado §2.6, pp. 116–117, Eqs. (2-104), (2-106)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(info), FadeIn(sg), run_time=1.0)
            self.at(t, T[1][0])
            self.play(Write(frm[0]), FadeIn(frm[2]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Write(frm[1]), run_time=1.5)

        qn = MathTex(r"\nu = 0:\ \mathbf v\,?", font_size=MT, color=YELLOW).move_to([RX + 0.1, -2.7, 0])
        with self.S("Before I show it. At periapsis, nu is zero. Which way does v point?", tone="question") as t:
            self.play(FadeIn(qn), run_time=0.8)
        self.wait(PAUSE)

        with self.S("Straight along q. Its first component, minus sine nu, is zero there.",
                    cite="Vallado §2.6, p. 117, Eq. (2-106)") as t:
            self.play(FadeOut(qn), nut.animate.set_value(0.0), run_time=2.0)
            self.play(Indicate(frm[1], color=YELLOW, scale_factor=1.05), run_time=1.2)

        # three turns, from N to PQW (3-D)
        v = self.V
        earth, disc, axes = self.earth(), self.eq_disc(), self.axes_n()
        orb = self.orbit3(EX["a"], EX["e"], EX["i"], EX["Om"], EX["w"], color=GREY_B, sw=4, fill=False)
        s1, s2, s3 = ValueTracker(0), ValueTracker(0), ValueTracker(0)
        cols3 = [EC, EC, HC]

        def triad():
            M = R3(EX["w"] * D2R * s3.get_value()) @ R1(EX["i"] * D2R * s2.get_value()) @ R3(EX["Om"] * D2R * s1.get_value())
            g = VGroup()
            for k in range(3):
                g.add(vec3(v, 13500 * M[k] * (1.1 if k == 2 else 1.0), cols3[k], 7, 0.24))
            return g
        tri = always_redraw(triad)
        steps = VGroup(MathTex(r"1.\ \text{about } \hat{\mathbf z}\text{ by } \Omega", font_size=MS, color=NC),
                       MathTex(r"2.\ \text{about } \mathbf n\text{ by } i", font_size=MS, color=HC),
                       MathTex(r"3.\ \text{about } \hat{\mathbf w}\text{ by } \omega", font_size=MS, color=EC)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to([RX, 1.2, 0])
        txt = ("Next, turn a copy of frame N into PQW, in three elementary turns. First turn about z by capital "
               "Omega, to the node. Then tilt about the node line by i. Last, turn about w by omega, to periapsis.")
        with self.S(txt, cite="Vallado §2.6, pp. 118–119; §3.3.3, p. 162, Eq. (3-15)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(earth), FadeIn(disc), FadeIn(axes), FadeIn(orb), FadeIn(tri)], keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(steps[0]), s1.animate.set_value(1), run_time=2.0)
            self.at(t, T[2][0])
            self.play(FadeIn(steps[1]), s2.animate.set_value(1), run_time=2.0)
            self.at(t, T[3][0])
            self.play(FadeIn(steps[2]), s3.animate.set_value(1), run_time=2.0)
        tri.clear_updaters()
        tl = VGroup(lab3(v, r"\hat{\mathbf p}", 13500 * A_EX[0], EC, (0.35, 0.1)),
                    lab3(v, r"\hat{\mathbf q}", 13500 * A_EX[1], EC, (0.0, 0.35)),
                    lab3(v, r"\hat{\mathbf w}", 13500 * 1.1 * A_EX[2], HC, (-0.35, 0.1)))
        fr = VGroup(MathTex(r"A_{PN}:\ 3\text{-}1\text{-}3,\ \ \Omega,\ i,\ \omega", font_size=MS),
                    MathTex(r"\mathbf r_N = A_{PN}^T\,\mathbf r_P", font_size=MT, color=RC),
                    Text("the order of the product: your exercise", font_size=TS, color=GREY_B)
                    ).arrange(DOWN, buff=0.35).move_to([RX, -1.5, 0])
        self.fitw(fr, RBOX[1] - RBOX[0] - 0.15)
        txt = ("This is a three one three sequence, as in Module one. It gives the matrix A P N. Then r in N is A P N "
               "transpose, times r in P. Writing the product in the right order is your job in the notebook.")
        with self.S(txt, cite="lesson m03 L2; Vallado §2.6, p. 119; §3.3.3, p. 162, Eq. (3-15)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(tl), run_time=0.8)
            self.play(FadeIn(fr[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Write(fr[1]), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(fr[2]), run_time=1.0)

        pos = _r
        sat3 = VGroup(vec3(v, pos, RC, 6, 0.22), Dot(v.p(pos), radius=0.12, color=WHITE))
        chk = VGroup(VGroup(MathTex(r"\mathbf r_P =", font_size=MS, color=RC), colv(RP_SHOW, 0, MS, RC)).arrange(RIGHT, buff=0.15),
                     MathTex(r"\Downarrow\ A_{PN}^T", font_size=MS),
                     VGroup(MathTex(r"\mathbf r_N =", font_size=MS, color=RC), colv(R_SHOW, 0, MS, RC),
                            MathTex(r"\mathrm{km}", font_size=MS, color=RC)).arrange(RIGHT, buff=0.15)
                     ).arrange(DOWN, buff=0.25).move_to([RX, 0.0, 0])
        self.fitw(chk, RBOX[1] - RBOX[0] - 0.2)
        same = Text("the same r as in chapter 3", font_size=TS, color=YELLOW)
        txt = "Let's check it with our example. Rotate r in P, and out comes the same r in N we started from."
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(steps), FadeOut(fr), run_time=0.6)
            self.play(FadeIn(chk[0]), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(chk[1]), FadeIn(chk[2]), FadeOut(tl), FadeOut(tri), FadeIn(sat3), run_time=1.5)   # r lies near q
            same.next_to(chk, DOWN, buff=0.3)
            if same.get_bottom()[1] < CY0 + 0.05:
                same.shift((CY0 + 0.05 - same.get_bottom()[1]) * UP)
            self.play(FadeIn(same), run_time=0.8)
            with self.key_after(t, "In PQW, the state is simple. Three turns of the frame, capital Omega, i, "
                                   "then omega, connect it to N.", cite="Vallado §2.6, pp. 116–119, Eqs. (2-104), (2-106)") as t2:
                self.seq(t2, [(Indicate(chk[1], color=WHITE, scale_factor=1.15), 1.5)])

    # ==================================================================
    # 5 · When angles vanish
    # ==================================================================
    def ch_special(self):
        hd = self.heading("5 · When angles vanish")
        v = View(*VIEW_SPECIAL)            # from higher up: angles in the equator, measured from x, stay readable
        pts = orbit_pts(EX["a"], EX["e"], EX["i"], EX["Om"], EX["w"])
        disc_ = [22000 * np.array([np.cos(t), np.sin(t), 0]) for t in np.linspace(0, 2 * np.pi, 13)]
        v.fit(pts + disc_ + [[0, 0, 15500]], LBOX, pad=0.35)
        self.V = v
        earth, disc, axes = self.earth(), self.eq_disc(), self.axes_n()
        et = ValueTracker(EX["e"])
        it = ValueTracker(EX["i"])
        wq = ValueTracker(EX["w"])
        Om = EX["Om"]
        W_EQ = -10.0                     # equatorial picture: e at 30 deg, between the x and y axes, on the near side

        def frame_now():
            return a_pn(Om * D2R, it.get_value() * D2R, wq.get_value() * D2R)

        def orb_f():
            return self.orbit3(EX["a"], et.get_value(), it.get_value(), Om, wq.get_value())
        orb = always_redraw(orb_f)

        def e_f():
            A = frame_now()
            L_ = 20000 * et.get_value()
            if et.get_value() < 0.03:
                return VGroup()
            tip = (R_E + L_) * A[0]
            return VGroup(vec3(v, tip, EC, 7, 0.24), lab3(v, r"\mathbf e", tip, EC, (0.32, 0.12)))
        ev = always_redraw(e_f)
        q = Text("circular: where is periapsis?", font_size=TX, color=YELLOW).move_to([RX, 1.6, 0])
        self.fitw(q, RBOX[1] - RBOX[0] - 0.1)
        with self.S("Now the edge cases. Make the orbit circular. Where is periapsis?", tone="question") as t:
            self.swap([FadeIn(hd), FadeIn(earth), FadeIn(disc), FadeIn(axes), FadeIn(orb), FadeIn(ev)], rt=1.0)
            self.play(et.animate.set_value(0.0), FadeIn(q), run_time=max(1.5, t.remaining - 0.3))
        self.wait(PAUSE)

        # circular, inclined: argument of latitude
        u_ = (EX["w"] + EX["nu"]) * D2R
        A0 = a_pn(Om * D2R, EX["i"] * D2R, 0.0)            # in the plane, from the node
        ndir, wdir = A0[0], A0[2]
        posc = EX["a"] * (np.cos(u_) * A0[0] + np.sin(u_) * A0[1])
        nv = VGroup(vec3(v, 15500 * ndir, NC, 7, 0.24), lab3(v, r"\mathbf n", 15500 * ndir, NC, (0.0, -0.38)))
        rvec = VGroup(vec3(v, posc, RC, 6, 0.22), Dot(v.p(posc), radius=0.12, color=WHITE),
                      lab3(v, r"\mathbf r", posc, RC, (-0.3, 0.3)))
        uarc = arc3(v, wdir, ndir, u_, 9500, SC_, 6)
        ul = lab3(v, "u", 9500 * unit(rot_about(wdir, ndir, u_ / 2)), SC_, (0.0, 0.35))
        f_c = VGroup(MathTex(r"e = 0:\ \omega,\ \nu\ \text{undefined}", font_size=MS, color=EC),
                     MathTex(r"u = \omega + \nu", font_size=MT, color=SC_),
                     Text("argument of latitude: node to r", font_size=TS, color=SC_)
                     ).arrange(DOWN, buff=0.35).move_to([RX, 0.9, 0])
        self.fitw(f_c, RBOX[1] - RBOX[0] - 0.15)
        txt = ("There is none. With e equal to zero, omega and nu are undefined. But the two added together still make sense. The "
               "argument of latitude runs from the node to r.")
        with self.S(txt, cite="Vallado §2.4.1, pp. 100, 102, Eqs. (2-89), (2-90)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(q), FadeIn(f_c[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(nv), FadeIn(rvec), FadeIn(f_c[1]), run_time=1.2)
            self.at(t, T[3][0])
            self.play(Create(uarc), FadeIn(ul), FadeIn(f_c[2]), run_time=1.5)

        # equatorial, not circular: true longitude of periapsis
        def n_f():
            sc = np.sin(it.get_value() * D2R) / np.sin(EX["i"] * D2R)
            tip = 15500 * sc * ndir
            if np.linalg.norm(tip) < 1.3 * R_E:
                return VGroup()
            return VGroup(vec3(v, tip, NC, 7, 0.24), lab3(v, r"\mathbf n", tip, NC, (0.0, -0.38)))
        nlive = always_redraw(n_f)
        wt = (Om + W_EQ) * D2R                            # equatorial: angle from x to e
        wtarc = arc3(v, [0, 0, 1], [1, 0, 0], wt, 13500, SC_, 6)
        wtl = lab3(v, r"\tilde\omega_{\text{true}}", 13500 * np.array([np.cos(wt / 2), np.sin(wt / 2), 0]), SC_, (0.3, -0.45))
        f_e = VGroup(MathTex(r"i = 0:\ \mathbf n = \mathbf 0,\ \Omega\ \text{undefined}", font_size=MS, color=NC),
                     MathTex(r"\tilde\omega_{\text{true}}:\ \hat{\mathbf x} \to \mathbf e", font_size=MT, color=SC_),
                     Text("true longitude of periapsis", font_size=TS, color=SC_)
                     ).arrange(DOWN, buff=0.35).move_to([RX, 0.9, 0])
        self.fitw(f_e, RBOX[1] - RBOX[0] - 0.15)
        txt = ("Now lay an elliptical orbit in the equator. The node vector shrinks to zero, so capital Omega is "
               "undefined. Use the true longitude of periapsis instead, the angle from x to the eccentricity vector.")
        with self.S(txt, cite="Vallado §2.4.1, pp. 99, 101, Eq. (2-87)") as t:
            T = self.sent_times(t, txt)
            self.remove(nv)
            self.add(nlive)
            self.play(FadeOut(rvec), FadeOut(uarc), FadeOut(ul), FadeOut(f_c), et.animate.set_value(EX["e"]),
                      run_time=1.2)
            self.play(it.animate.set_value(0.0), wq.animate.set_value(W_EQ), run_time=2.0)
            self.at(t, T[1][0])
            self.play(FadeIn(f_e[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Create(wtarc), FadeIn(wtl), FadeIn(f_e[1]), FadeIn(f_e[2]), run_time=1.5)

        lam = 40 * D2R
        posl = EX["a"] * np.array([np.cos(lam), np.sin(lam), 0])
        rl_ = VGroup(vec3(v, posl, RC, 6, 0.22), Dot(v.p(posl), radius=0.12, color=WHITE),
                     lab3(v, r"\mathbf r", posl, RC, (0.3, -0.3)))
        larc = arc3(v, [0, 0, 1], [1, 0, 0], lam, 11500, SC_, 6)
        ll = lab3(v, r"\lambda_{\text{true}}", 11500 * np.array([np.cos(lam / 2), np.sin(lam / 2), 0]), SC_, (0.3, -0.45))
        f_ce = VGroup(MathTex(r"\lambda_{\text{true}}:\ \hat{\mathbf x} \to \mathbf r", font_size=MT, color=SC_),
                      Text("true longitude", font_size=TS, color=SC_)).arrange(DOWN, buff=0.35).move_to([RX, -1.6, 0])
        txt = "If the orbit is circular and equatorial, only one angle is left. The true longitude runs from x to r."
        with self.S(txt, cite="Vallado §2.4.1, p. 103, Eq. (2-92)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(wtarc), FadeOut(wtl), et.animate.set_value(0.0), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(rl_), Create(larc), FadeIn(ll), FadeIn(f_ce), run_time=1.5)

        # the course rule (table)
        def cell(s, col=WHITE, tex=True):
            return MathTex(s, font_size=MS, color=col) if tex else Text(s, font_size=TS, color=col)
        rows_ = [("case", r"\Omega", r"\omega", r"\nu"),
                 ("circular, inclined", r"\Omega", "0", "u"),
                 ("equatorial", "0", r"\tilde\omega_{\text{true}}", r"\nu"),
                 ("circular, equatorial", "0", "0", r"\lambda_{\text{true}}")]
        tab = VGroup()
        for k, row in enumerate(rows_):
            col = GREY_B if k == 0 else WHITE
            tab.add(cell(row[0], col, tex=False))
            for s in row[1:]:
                c = SC_ if s in ("u", r"\tilde\omega_{\text{true}}", r"\lambda_{\text{true}}") else (GREY_B if s == "0" else col)
                tab.add(cell(s, c))
        tab.arrange_in_grid(rows=4, cols=4, buff=(0.7, 0.45), col_alignments="lccc")
        self.fitw(tab, CX1 - CX0 - 0.4)
        tab.move_to([0, 0.5, 0])
        sub_ = Text("Vallado, Eqs. 2-105 and 2-107: the same substitution", font_size=TS, color=GREY_B).move_to([0, -2.4, 0])
        self.fitw(sub_, CX1 - CX0 - 0.4)
        txt = ("Your code follows one rule. Set the undefined angles to zero, and put the combined angle in the free "
               "slot. The textbook's algorithm makes the same substitution.")
        with self.S(txt, cite="lesson m03 L2; Vallado §2.6, pp. 117–118, Eqs. (2-105), (2-107)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(tab[:4])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[FadeIn(tab[4 * k:4 * k + 4]) for k in (1, 2, 3)], lag_ratio=0.5), run_time=2.4)
            self.at(t, T[2][0])
            self.play(FadeIn(sub_), run_time=1.0)

        # an almost circular orbit (face-on view of its plane, node to the right)
        Sn = 2.4 / NS["a"]
        F0 = np.array([LX + 0.3, -0.35, 0.0])
        circ = Circle(radius=Sn * NS["a"], color=GREY_B, stroke_width=5).move_to(F0)
        circ.audit_ok = True
        e_d = Circle(radius=Sn * R_E, color=HC, stroke_width=4, fill_color=EARTH, fill_opacity=1).move_to(F0)
        e_d.audit_ok = True
        nax = arrow2(F0 + Sn * R_E * RIGHT, F0 + 2.95 * RIGHT, NC, 6, 0.22)
        nlab = MathTex(r"\mathbf n", font_size=MS, color=NC).next_to(nax.get_end(), DOWN, buff=0.15)
        uu = (NS["w"] + NS["nu"]) * D2R
        sp = F0 + Sn * NS["a"] * np.array([np.cos(uu), np.sin(uu), 0])
        rvn = VGroup(arrow2(F0 + Sn * R_E * np.array([np.cos(uu), np.sin(uu), 0]), sp, RC, 6, 0.22),
                     Dot(sp, radius=0.12, color=WHITE))
        rlab = MathTex(r"\mathbf r", font_size=MS, color=RC).move_to(sp + 0.42 * np.array([np.cos(uu), np.sin(uu), 0]))
        wtr = ValueTracker(NS0["w"])

        def peri_f():
            a_ = wtr.get_value() * D2R
            d = np.array([np.cos(a_), np.sin(a_), 0])
            Ro = Sn * NS["a"]
            g = VGroup(arrow2(F0 + (Ro + 0.05) * d, F0 + (Ro + 0.4) * d, EC, 7, 0.22),
                       Arc(radius=1.25, start_angle=0, angle=a_, arc_center=F0, color=EC, stroke_width=5))
            g.add(MathTex(r"\omega", font_size=MS, color=EC).move_to(F0 + 1.6 * np.array([np.cos(a_ / 2), np.sin(a_ / 2), 0])))
            g.add(Text("periapsis", font_size=TS, color=EC).next_to(F0 + (Ro + 0.4) * d, d, buff=0.08))
            for m in g:
                m.audit_ok = True
            return g
        pg = always_redraw(peri_f)
        wtr2 = ValueTracker(0.0)

        def vals_f():
            k = wtr2.get_value()
            wv = NS0["w"] + k * (NS1["w"] - NS0["w"])
            nv_ = NS0["nu"] + k * (NS1["nu"] - NS0["nu"])
            g = VGroup(MathTex(rf"\omega = {wv:.1f}^\circ", font_size=MT, color=EC),
                       MathTex(rf"\nu = {nv_:.1f}^\circ", font_size=MT, color=RC),
                       MathTex(rf"u = {wv + nv_:.1f}^\circ", font_size=MT, color=SC_))
            g.arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([RX + 0.3, -0.4, 0], aligned_edge=LEFT)
            g.align_to([RBOX[0] + 1.0, 0, 0], LEFT)
            return g
        vals = always_redraw(vals_f)
        e6 = MathTex(r"e = 10^{-6}", font_size=MT, color=EC).move_to([RBOX[0] + 1.0, 2.0, 0], aligned_edge=LEFT)
        e6.align_to([RBOX[0] + 1.0, 0, 0], LEFT)
        txt = ("Real orbits are never exactly circular or equatorial. Take an inclined orbit with an eccentricity of "
               "one in a million.")
        with self.S(txt, cite="Vallado §2.4.1, p. 101") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(e_d), Create(circ), GrowArrow(nax), FadeIn(nlab), FadeIn(rvn), FadeIn(rlab)],
                      keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(e6), FadeIn(pg), FadeIn(vals), run_time=1.2)

        push = arrow2(sp, sp + 0.9 * np.array([-np.sin(uu), np.cos(uu), 0]), VC, 7, 0.24)
        pl_ = MathTex(r"\text{push: } +1\ \mathrm{cm/s}", font_size=MS, color=VC).move_to([RBOX[0] + 1.0, -2.1, 0])
        pl_.align_to([RBOX[0] + 1.0, 0, 0], LEFT)
        with self.S("Before I show it. You push the satellite forward by one centimeter per second. What happens to "
                    "omega?", tone="question") as t:
            self.play(GrowArrow(push), FadeIn(pl_), run_time=1.0)
        self.wait(PAUSE)

        txt = ("Let's compute it. Small omega jumps by almost ninety degrees, and nu drops by the same amount. Their sum does "
               "not move at all.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(wtr.animate.set_value(NS1["w"]), wtr2.animate.set_value(1.0), FadeOut(e6), run_time=2.2)
            self.at(t, T[2][0])
            self.play(Circumscribe(vals[2], color=SC_, stroke_width=5, buff=0.1), run_time=1.2)
            eqn = Text("or another set: equinoctial elements", font_size=TS, color=GREY_B).move_to([RX, -2.75, 0])
            self.fitw(eqn, RBOX[1] - RBOX[0] - 0.1)
            with self.key_after(t, "Near a circular orbit, trust their sum. Or use another element set, built for "
                                   "these cases.", cite="Vallado §2.4.1, pp. 98 (footnote), 101; §2.4.3, p. 108") as t2:
                T2 = self.sent_times(t2, "Near a circular orbit, trust their sum. Or use another element set, built for "
                                         "these cases.", "key")
                self.play(Circumscribe(VGroup(rvn, rlab), color=SC_, stroke_width=5, buff=0.12), run_time=1.5)
                self.at(t2, T2[1][0])
                self.play(FadeIn(eqn), run_time=0.8)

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

        def box(i):
            x0, y0 = cells[i]
            return (x0 + 0.25, x0 + cw - 0.25, y0 + 0.75, y0 + ch - 0.1)

        def cap(i, mob):
            x0, y0 = cells[i]
            self.fitw(mob, cw - 0.2)
            return mob.move_to([x0 + cw / 2, y0 + 0.38, 0])

        def mini(i, el=(EX["a"], EX["e"], EX["i"], EX["Om"], EX["w"])):
            vv = View(*VIEW_AE)
            pts = orbit_pts(*el)
            disc_ = [21000 * np.array([np.cos(t), np.sin(t), 0]) for t in np.linspace(0, 2 * np.pi, 13)]
            vv.fit(pts + disc_ + [[0, 0, 14000]], box(i), pad=0.05)
            return vv
        # 1: the plane (i, Omega)
        v1 = mini(0)
        g = VGroup(self.eq_disc(v1, 21000), self.earth(v1), self.orbit3(*[EX[k] for k in ("a", "e", "i", "Om", "w")], v=v1),
                   vec3(v1, 17500 * unit(H_EX), HC, 6, 0.2), vec3(v1, 15000 * unit(N_EX), NC, 6, 0.2))
        out.append(VGroup(g, cap(0, MathTex(r"i,\ \Omega:\ \text{the plane}", font_size=MS))))
        # 2: in the plane (omega, nu)
        x0, y0 = cells[1]
        c = np.array([x0 + cw / 2 + 0.35, y0 + 0.75 + (ch - 0.85) / 2, 0])
        s_ = 1.15 / EX["a"]
        p_ = EX["a"] * (1 - EX["e"] ** 2)
        pts2 = [c + s_ * p_ / (1 + EX["e"] * np.cos(t)) * np.array([np.cos(t), np.sin(t), 0]) for t in np.linspace(0, 2 * np.pi, 121)]
        nu = EX["nu"] * D2R
        sp2 = c + s_ * p_ / (1 + EX["e"] * np.cos(nu)) * np.array([np.cos(nu), np.sin(nu), 0])
        wq = EX["w"] * D2R
        g = VGroup(polyline(pts2, GREY_B, 5), Dot(c, radius=0.13, color=HC), arrow2(c, c + 1.0 * RIGHT, EC, 6, 0.2),
                   arrow2(c, c + 0.95 * np.array([np.cos(-wq), np.sin(-wq), 0]), NC, 6, 0.2),
                   Arc(radius=0.62, start_angle=-wq, angle=wq, arc_center=c, color=EC, stroke_width=5),
                   arrow2(c, sp2, RC, 5, 0.18), Dot(sp2, radius=0.1, color=WHITE),
                   Arc(radius=0.45, start_angle=0, angle=nu, arc_center=c, color=RC, stroke_width=5))
        out.append(VGroup(g, cap(1, MathTex(r"\omega,\ \nu:\ \text{in the plane}", font_size=MS))))
        # 3: helper vectors
        v3 = mini(2)
        g = VGroup(self.earth(v3), vec3(v3, 17500 * unit(H_EX), HC, 6, 0.2), vec3(v3, 15000 * unit(N_EX), NC, 6, 0.2),
                   vec3(v3, (R_E + 8000) * unit(E_EX), EC, 6, 0.2))
        out.append(VGroup(g, cap(2, MathTex(r"\mathbf h,\ \mathbf n,\ \mathbf e \Rightarrow \arccos", font_size=MS))))
        # 4: PQW and three turns
        v4 = mini(3)
        g = VGroup(self.earth(v4), *[vec3(v4, 13000 * np.eye(3)[k] * (0.94 if k == 2 else 1), GREYN, 5, 0.18) for k in range(3)],
                   *[vec3(v4, 13000 * A_EX[k] * (1.1 if k == 2 else 1), [EC, EC, HC][k], 6, 0.2) for k in range(3)])
        out.append(VGroup(g, cap(3, MathTex(r"N\ \xrightarrow{\Omega,\,i,\,\omega}\ PQW", font_size=MS))))
        # 5: special cases
        x0, y0 = cells[4]
        c = np.array([x0 + cw / 2, y0 + 0.75 + (ch - 0.85) / 2, 0])
        g = VGroup(Circle(radius=1.0, color=GREY_B, stroke_width=5).move_to(c), Dot(c, radius=0.13, color=HC),
                   arrow2(c, c + 1.25 * RIGHT, NC, 6, 0.2),
                   arrow2(c, c + 1.0 * np.array([np.cos(2.4), np.sin(2.4), 0]), RC, 5, 0.18),
                   Arc(radius=0.5, start_angle=0, angle=2.4, arc_center=c, color=SC_, stroke_width=5))
        for m in g:
            m.audit_ok = True
        out.append(VGroup(g, cap(4, MathTex(r"u,\ \lambda_{\text{true}}:\ \text{combined}", font_size=MS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("The inclination and capital Omega place the plane. Small omega and nu place periapsis and the satellite. "
               "Three helper vectors give every angle through a dot product.")
        with self.S(txt, cite="Vallado §2.4.1, pp. 99–100, Eqs. (2-82)–(2-86); §2.5, p. 114, Algorithm 9",
                    tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][1], color=WHITE, scale_factor=1.1), run_time=0.9)
            for k in range(1, 3):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)
        txt = ("Arc cosine needs a quadrant check for three of the angles. PQW and three turns bring the state back. "
               "Near circular or equatorial orbits, use the combined angles.")
        with self.S(txt, cite="Vallado §2.5, p. 114; §2.6, pp. 116–119; §2.4.1, pp. 98, 101–103", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[2][1], color=WHITE, scale_factor=1.1), run_time=0.9)
            self.at(t, max(0.0, T[1][0] - 0.3))
            self.play(FadeIn(th[3], scale=0.9), run_time=0.9)
            self.at(t, max(0.0, T[2][0] - 0.3))
            self.play(FadeIn(th[4], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=VC),
                     Text("sliders: plane, ellipse or satellite?  ·  D3, D4  ·  gnclab check m03.L2", font_size=TX,
                          color=GREY_B)).arrange(DOWN, buff=0.45).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        with self.S("Now open the lesson notebook and move the sliders. Watch which elements move the plane, the "
                    "ellipse, or only the satellite. Then derive D three and D four on paper, and run the lesson "
                    "check.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
