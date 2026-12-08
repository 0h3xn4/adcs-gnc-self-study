"""m03.L4 - Frames and time (animated lecture).

Built on the approved M01 lectures and M03 L1-L3 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M03):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy from the same values the
  narration uses (asserted below);
- all pictures are flat 2-D sketches (top view of the Earth from the north pole,
  side views); exaggerated angles and flattening are captioned as such;
- after every animation a layout check reports content outside the grid,
  text below the phone minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m03.py, lesson m03 L4): the lecture does not show or say the
ECEF z coordinate of a geodetic point (derivation D8), and the code below does not contain it
either: points on the drawn ellipses are found numerically from the direction of the normal.
It does not give the ECEF-to-geodetic algorithm (it names Vallado's iteration and M&C's closed
form only), does not give the RIC velocity components (drill m03.local-frames), and does not
answer the check-yourself questions on the ground-track shift or on where I and v differ most.
It names D8, the notebook and "gnclab check m03.L4" instead.

Course conventions (lesson m03 L4): passive R3, r_ECEF = R3(theta_GMST) r_ECI (M&C Eq. 2.67);
GMST from Vallado Eq. (3-47) with T in Julian centuries of UT1; RIC = Vallado's RSW with
R = r/r, C = h/h, I = C x R; LVLH as M&C Eq. (2.78): z = -R, y = -C, x = y x z.
Every cited narration block is listed in L4_frames_and_time.sources.md.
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


def center_of(box):
    return np.array([(box[0] + box[1]) / 2, (box[2] + box[3]) / 2, 0.0])


# colours (one meaning each, the whole lecture)
ECI_C = GREY_B                    # ECI axes, inertial things
ECEF_C = "#58c4dd"                # ECEF axes, the turning Earth's frame
GRW = YELLOW                      # Greenwich meridian, highlights, results
VC = YELLOW                       # velocity
RC_, IC_, CC_ = RED, GREEN, BLUE  # R, I, C axes
LV = ORANGE                       # LVLH axes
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
# numbers (numpy only); narration and screen use exactly these
# ----------------------------------------------------------------------------
MU = 398600.4418                  # km^3/s^2 (lesson m03 L1)
A_WGS = 6378.137                  # km, WGS-84 semi-major axis (M&C p. 34)
B_WGS = 6356.7523142              # km, WGS-84 semi-minor axis (M&C p. 34)
W_E = 7.292115e-5                 # rad/s (Vallado p. 132)
D2R = np.pi / 180

F_WGS = (A_WGS - B_WGS) / A_WGS
E2_WGS = F_WGS * (2 - F_WGS)
assert abs(1 / F_WGS - 298.257) < 1e-3 and abs((A_WGS - B_WGS) - 21.38) < 0.01   # "about twenty one km"
assert abs(E2_WGS - (1 - (1 - F_WGS) ** 2)) < 1e-15                              # M&C Eq. (2.72)

# intro: speed at 400 km, GPS - UTC in 2009 (Vallado Table 3-4: dAT = 34 s, GPS - UTC = dAT - 19 s)
V400 = np.sqrt(MU / (A_WGS + 400.0))
GPS_UTC_2009 = 34 - 19
assert round(V400, 1) == 7.7 and GPS_UTC_2009 == 15
D_GPS = GPS_UTC_2009 * V400
assert 110 < D_GPS < 120 and round(D_GPS) == 115                                  # "more than a hundred km"

# chapter 1: UT1 - UTC (Vallado Table 3-4) and the error of UT1 = UTC on the equator
DUT1 = [(1988.0, 0.3643), (1989.0, -0.1166), (1989.5, -0.38617), (1990.0, 0.32864), (1991.0, 0.61867),
        (1992.0, -0.1253), (1992.5, 0.44291), (1993.0, 0.06202), (1993.5, 0.59883), (1994.0, 0.19928),
        (1994.5, 0.78267), (1995.0, 0.3985), (1996.0, 0.55529), (1997.0, -0.111026), (1997.5, 0.526894),
        (1998.0, 0.218143), (1999.0, 0.716637), (2000.0, 0.3555), (2001.0, 0.0932276), (2002.0, -0.1158223),
        (2003.0, -0.289318), (2004.0, -0.3895908), (2005.0, -0.5039024), (2005.999, -0.661123),
        (2006.0, 0.3388335), (2009.0, 0.4071728)]
assert max(abs(v) for _, v in DUT1) < 0.9
ERR_UT1 = 0.9 * W_E * A_WGS
assert round(ERR_UT1, 2) == 0.42                                                  # "about zero point four km"


# chapter 2: Julian date (Vallado Algorithm 14), 20 March 2026, 14:30 UT1
def INT(x):
    return float(np.trunc(x))


def jd_terms(Y, M, D, h, m, s):
    return [367 * Y, -INT(7 * (Y + INT((M + 9) / 12)) / 4), INT(275 * M / 9), D, 1721013.5,
            (h + m / 60 + s / 3600) / 24]


JD_EX = (2026, 3, 20, 14, 30, 0)
TERMS = jd_terms(*JD_EX)
JD_VAL = sum(TERMS)
assert TERMS[:5] == [743542, -3547.0, 91.0, 20, 1721013.5] and abs(TERMS[5] - 14.5 / 24) < 1e-15
# independent check: days since J2000.0 (2000-01-01 12:00) with Python's calendar
import datetime as _dt
assert abs(JD_VAL - (2451545.0 + (_dt.datetime(2026, 3, 20, 14, 30) - _dt.datetime(2000, 1, 1, 12)).total_seconds()
                     / 86400)) < 1e-9
assert abs(sum(jd_terms(1996, 10, 26, 14, 20, 0)) - 2450383.09722222) < 1e-7      # Vallado Example 3-4 (check only)
T_EX = (JD_VAL - 2451545.0) / 36525
assert f"{JD_VAL:.4f}" == "2461120.1042" and f"{T_EX:.4f}" == "0.2622"           # "about 2.46 million", "about 0.26"


# chapter 3: GMST (Vallado Eq. 3-47), in seconds, reduced to one day, then degrees
def gmst_deg(T):
    s = 67310.54841 + (876600 * 3600 + 8640184.812866) * T + 0.093104 * T ** 2 - 6.2e-6 * T ** 3
    return (s % 86400.0) / 240.0


TH0 = gmst_deg(0.0)
TH1 = gmst_deg(1.0 / 36525)
assert f"{TH0:.2f}" == "280.46" and f"{TH1:.2f}" == "281.45"
assert abs(TH0 - 67310.54841 / 240) < 1e-12 and round(67310.54841) == 67311 and int(67310.54841) == 67310
TURN = 360 + (TH1 - TH0)
assert 0.98 < TH1 - TH0 < 0.99 and f"{TURN:.2f}" == "360.99"                        # "once, plus almost one degree"
assert abs(gmst_deg((2448855.009722 - 2451545.0) / 36525) - 152.5788) < 1e-3     # Vallado Example 3-5 (check only)


# chapter 4: ECI -> ECEF at T = 0, precession, equator speed
def R3(a):
    return np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1.0]])


R_ECI = np.array([7000.0, 0.0, 0.0])
R_ECEF = R3(TH0 * D2R) @ R_ECI
assert np.allclose(np.round(R_ECEF, 1), [1270.9, 6883.7, 0.0])
assert np.allclose(R3(TH0 * D2R).T @ R_ECEF, R_ECI)
PREC_DEG = 50 / 3600 * 25
PREC_KM = PREC_DEG * D2R * 7000
assert f"{PREC_DEG:.2f}" == "0.35" and round(PREC_KM) == 42
V_EQ = W_E * A_WGS
assert f"{V_EQ:.3f}" == "0.465" and round(V_EQ, 2) == 0.47
assert np.allclose(np.cross([0, 0, W_E], [A_WGS, 0, 0]), [0, V_EQ, 0])


# chapter 5: geodetic vs geocentric latitude on WGS-84, found numerically (no closed formula
# for the surface point is written here: the point is the one whose ellipse normal has the
# given direction)
def surface_point(phi, a, b):
    """(x, z) on the meridian ellipse x^2/a^2 + z^2/b^2 = 1 whose outward normal makes angle phi
    with the equator; bisection on the parametric angle beta."""
    lo, hi = 0.0, np.pi / 2
    for _ in range(80):
        beta = (lo + hi) / 2
        x, z = a * np.cos(beta), b * np.sin(beta)
        ang = np.arctan2(z / b ** 2, x / a ** 2)        # direction of the gradient = the normal
        lo, hi = (beta, hi) if ang < phi else (lo, beta)
    beta = (lo + hi) / 2
    return np.array([a * np.cos(beta), b * np.sin(beta)])


def lat_diff_curve(n=181):
    phis = np.linspace(0, 90, n)
    d = []
    for p in phis:
        if p >= 90:
            d.append(0.0)
            continue
        x, z = surface_point(p * D2R, A_WGS, B_WGS)
        d.append(p - np.degrees(np.arctan2(z, x)))
    return phis, np.array(d)


LAT_PHI, LAT_D = lat_diff_curve()
_k = int(np.argmax(LAT_D))
assert abs(LAT_D[0]) < 1e-9 and abs(LAT_D[-1]) < 1e-9
assert 44 <= LAT_PHI[_k] <= 46 and f"{LAT_D[_k]:.2f}" == "0.19" and LAT_D[_k] * 60 < 12   # M&C: 12 arcmin at most
assert 20 < LAT_D[_k] * D2R * A_WGS < 22                                                    # Vallado: "about 20 km"
# N (M&C Eq. 2.73) equals the length of the normal from the surface to the z axis
_x, _z = surface_point(40 * D2R, A_WGS, B_WGS)
assert abs(_x / np.cos(40 * D2R) - A_WGS / np.sqrt(1 - E2_WGS * np.sin(40 * D2R) ** 2)) < 1e-6

# chapter 6: an eccentric orbit for the RIC picture (shape only)
E_RIC = 0.5


def ric_axes(nu, e=E_RIC):
    """R, I (in-plane, C out of the screen) and the velocity direction at true anomaly nu."""
    R = np.array([np.cos(nu), np.sin(nu), 0.0])
    C = np.array([0, 0, 1.0])
    I = np.cross(C, R)
    v = np.array([-np.sin(nu), e + np.cos(nu), 0.0])
    return R, I, v / np.linalg.norm(v)


for _nu in (0.0, np.pi):
    _R, _I, _v = ric_axes(_nu)
    assert np.allclose(_I, _v)                                   # periapsis, apoapsis: I along v
_R, _I, _v = ric_axes(1.2)
assert np.degrees(np.arccos(_I @ _v)) > 10                       # elsewhere: v leans away from I
assert np.allclose(np.cross(-np.array([0, 0, 1.0]), -_R), _I)   # LVLH x = y x z = I (M&C 2.78 with C out of screen)


# ----------------------------------------------------------------------------
# drawing helpers (as in M03 L2)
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


def polyline(points, color, sw=5, opacity=1.0):
    m = VMobject(stroke_color=color, stroke_width=sw, stroke_opacity=opacity)
    m.set_points_as_corners([np.asarray(p, float) for p in points])
    m.audit_ok = True
    return m


def dashed(a, b, color, sw=4):
    d = DashedLine(np.asarray(a, float), np.asarray(b, float), color=color, stroke_width=sw, dash_length=0.12)
    d.audit_ok = True
    return d


def ok(*mobs):
    for m in mobs:
        m.audit_ok = True
    return mobs[0] if len(mobs) == 1 else mobs


def place_label(lab, tip, d, gap=0.1):
    n = np.linalg.norm(d[:2])
    d = d / n if n > 1e-3 else UP
    r = 0.5 * (lab.width * abs(d[0]) + lab.height * abs(d[1]))
    lab.move_to(tip + d * (gap + r))
    return lab


def out_sym(c, r=0.2, color=CC_):
    """Vector out of the screen."""
    g = VGroup(Circle(r, color=color, stroke_width=5).move_to(c), Dot(c, radius=0.07, color=color))
    for m in g:
        m.audit_ok = True
    return g


def in_sym(c, r=0.2, color=LV):
    """Vector into the screen."""
    s = r * 0.7
    g = VGroup(Circle(r, color=color, stroke_width=5).move_to(c),
               Line(c + np.array([-s, -s, 0]), c + np.array([s, s, 0]), color=color, stroke_width=5),
               Line(c + np.array([-s, s, 0]), c + np.array([s, -s, 0]), color=color, stroke_width=5))
    for m in g:
        m.audit_ok = True
    return g


def earth_disc(c, R):
    d = Circle(radius=R, color=ECEF_C, stroke_width=4, fill_color=EARTH, fill_opacity=1).move_to(c)
    d.audit_ok = True
    return d


def gw_line(c, R, th):
    """Greenwich meridian seen from above the north pole: a line from the centre to the rim."""
    g = VGroup(Line(c, c + R * dirv(th), color=GRW, stroke_width=6), Dot(c + R * dirv(th), radius=0.1, color=GRW))
    for m in g:
        m.audit_ok = True
    return g


def axis(c, L, ang, color, tex, sw=6, size=MS, gap=0.1):
    tip = c + L * dirv(ang)
    ar = arrow2(c, tip, color, sw, 0.24)
    ar.audit_ok = True
    lab = place_label(MathTex(tex, font_size=size, color=color), tip, dirv(ang), gap)
    return VGroup(ar, lab)


def angle_arc(c, r, a0, a1, color, sw=5):
    m = Arc(radius=r, start_angle=a0 * D2R, angle=(a1 - a0) * D2R, arc_center=c, color=color, stroke_width=sw)
    m.audit_ok = True
    return m


# ----------------------------------------------------------------------------
# the lecture
# ----------------------------------------------------------------------------
class Lecture(LectureScene):
    lecture_id = "m03.L4"
    title = "Frames and time"

    # -- checks (as in M01-M03) ----------------------------------------------------------
    def play(self, *args, **kwargs):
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
        self.ch_clocks()
        self.ch_jd()
        self.ch_gmst()
        self.ch_ecef()
        self.ch_geodetic()
        self.ch_ric()
        self.ch_recap()

    # ==================================================================
    # shared pictures
    # ==================================================================
    EC = np.array([LX + 0.2, -0.35, 0.0])    # Earth centre, top views (left panel)
    ER = 1.6                                  # Earth radius, top views

    def top_view(self, th, eci=True, ecef=False, gw=True, c=None, R=None):
        """Earth seen from above the north pole: disc, Greenwich line at angle th (deg),
        ECI axes (grey, long) and ECEF axes (blue, short, x through Greenwich)."""
        c = self.EC if c is None else c
        R = self.ER if R is None else R
        g = VGroup(earth_disc(c, R))
        if gw:
            g.add(gw_line(c, R, th))
        if eci:
            g.add(axis(c, R + 1.15, 0, ECI_C, r"\hat{\mathbf x}"), axis(c, R + 0.95, 90, ECI_C, r"\hat{\mathbf y}"))
        if ecef:
            g.add(axis(c, R + 0.45, th, ECEF_C, r"\hat{\mathbf x}", gap=0.08),
                  axis(c, R + 0.45, th + 90, ECEF_C, r"\hat{\mathbf y}", gap=0.08))
        return g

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

        c0 = np.array([-3.2, -0.25, 0])
        RO = 2.2                                    # drawn orbit radius (sketch)
        earth = earth_disc(c0, 1.45)
        orbit = ok(Circle(radius=RO, color=GREY_B, stroke_width=4).move_to(c0))
        ang = ValueTracker(150)
        sat = always_redraw(lambda: Dot(c0 + RO * dirv(ang.get_value()), radius=0.13, color=WHITE))
        note = Text("sketch, not to scale", font_size=TS, color=GREY_B).move_to([-3.2, -2.85, 0])
        txt = ("Welcome to lesson four, the last lesson of Module three. Vallado puts it simply. In astrodynamics, "
               "time is critical, because objects move so far, so quickly.")
        with self.S(txt, cite="Vallado §3.5, p. 174") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeOut(card), FadeIn(earth), Create(orbit), FadeIn(note), run_time=1.5)
            self.add(sat)
            self.play(ang.animate.set_value(60), run_time=max(1.5, t.remaining - 0.4), rate_func=linear)

        seg = always_redraw(lambda: ok(Arc(radius=RO, start_angle=(ang.get_value() + 12) * D2R, angle=-12 * D2R,
                                           arc_center=c0, color=YELLOW, stroke_width=10)))
        v_lab = MathTex(r"v \approx " + f"{V400:.1f}" + r"\ \mathrm{km/s}", font_size=MT, color=WHITE)
        one = MathTex(r"1\ \mathrm{s} \;\longrightarrow\; " + f"{V400:.1f}" + r"\ \mathrm{km}", font_size=MT, color=YELLOW)
        alt = Text("circular orbit, 400 km up", font_size=TS, color=GREY_B)
        grp = VGroup(alt, v_lab, one).arrange(DOWN, buff=0.45).move_to([RX + 0.2, 0.3, 0])
        txt = "Let's compute it. At four hundred kilometres, a satellite covers about seven point seven kilometres every second."
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(alt), FadeIn(v_lab), run_time=1.2)
            self.add(seg)
            self.at(t, T[1][0] + 1.0)
            self.play(FadeIn(one, shift=0.2 * RIGHT), ang.animate.set_value(40), run_time=2.0, rate_func=linear)

        # GPS time vs UTC (Vallado p. 181, Table 3-4)
        y1, y2 = 1.2, -0.3
        x0, x1 = -4.0, 6.2
        sc = 0.22                                   # units per second
        tnow = 1.0
        ruler = VGroup()
        for y, name, col in ((y1, "UTC", WHITE), (y2, "GPS time", ECEF_C)):
            ruler.add(Line([x0, y, 0], [x1, y, 0], color=col, stroke_width=5))
            for k in range(0, 26, 5):
                ruler.add(Line([x0 + 0.5 + k * sc * 2, y - 0.12, 0], [x0 + 0.5 + k * sc * 2, y + 0.12, 0],
                               color=col, stroke_width=4))
            ruler.add(Text(name, font_size=TX, color=col).move_to([0, y, 0]).align_to([CX0 + 0.1, 0, 0], LEFT))
        for m in ruler:
            if isinstance(m, Line):
                m.audit_ok = True
        m_utc = Triangle(color=WHITE, fill_opacity=1, stroke_width=4).scale(0.16).rotate(PI).move_to([tnow, y1 + 0.32, 0])
        m_gps = Triangle(color=ECEF_C, fill_opacity=1, stroke_width=4).scale(0.16).rotate(PI).move_to(
            [tnow + GPS_UTC_2009 * sc, y2 + 0.32, 0])
        br = BraceBetweenPoints([tnow, y2 - 0.25, 0], [tnow + GPS_UTC_2009 * sc, y2 - 0.25, 0], DOWN, color=YELLOW)
        br_lab = Text(f"{GPS_UTC_2009} s ahead (2009)", font_size=TX, color=YELLOW).next_to(br, DOWN, buff=0.15)
        link = ok(DashedLine([tnow, y1, 0], [tnow, y2, 0], color=GREY_B, stroke_width=4))
        facts = Text("starts 6 Jan 1980 · no leap seconds", font_size=TS, color=GREY_B).move_to([0.6, 2.4, 0])
        txt = ("Here is a real case. GPS satellites keep their own time scale. It started in January nineteen eighty, and "
               "it never adds leap seconds. By two thousand nine, it ran fifteen seconds ahead of UTC.")
        with self.S(txt, cite="Vallado §3.5.1, p. 181; §3.5.4, p. 191, Table 3-4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ruler)], rt=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(facts), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(m_utc), FadeIn(m_gps), Create(link), run_time=1.0)
            self.play(GrowFromCenter(br), FadeIn(br_lab), run_time=1.2)

        cost = MathTex(r"15\ \mathrm{s} \times " + f"{V400:.1f}" + r"\ \mathrm{km/s} \approx " + f"{D_GPS:.0f}"
                       + r"\ \mathrm{km}", font_size=MT, color=YELLOW).move_to([0.6, -2.5, 0])
        txt = ("Read the wrong clock, and a satellite at four hundred kilometres is off by more than a hundred kilometres "
               "along its orbit.")
        with self.S(txt) as t:
            self.play(Write(cost), run_time=min(2.0, t.remaining))

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is Module three, lesson four. So far, your orbits live in an inertial frame. Today you tie them to "
               "the turning Earth and to the calendar. Module four then adds perturbations, and ground tracks.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[3], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Circumscribe(mods[3], color=YELLOW, stroke_width=5, buff=0.1), run_time=1.6)

        # recap of M03 L3 -------------------------------------------------------
        h_back = band_title("From lesson 3")
        th = self.l3_thumbs()
        txt = ("A quick look back at lesson three. Mean anomaly grows evenly with time. Kepler's equation links it to "
               "the eccentric anomaly, and Newton's method solves it. Then f and g carry r zero and v zero forward.")
        with self.S(txt, cite="Vallado §2.2, p. 46, Eq. (2-6); §2.2.5, p. 63; §2.3.1, p. 83, Eq. (2-58)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ turn a date into a Julian date and the Earth's angle", font_size=MS),
            Tex(r"2 $\,\cdot\,$ rotate ECI to ECEF, and say what that leaves out", font_size=MS),
            Tex(r"3 $\,\cdot\,$ place latitude, longitude and height in ECEF", font_size=MS),
            Tex(r"4 $\,\cdot\,$ build the RIC and LVLH frames", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.55)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do four things. Turn a date into a Julian date, and into the Earth's angle. Rotate "
               "ECI to ECEF, and say what that leaves out. Place latitude, longitude and height in ECEF. And build the "
               "RIC and LVLH frames.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(4):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["Which clock?", "Julian dates", "The Earth's angle: GMST", "From ECI to ECEF",
                        "Latitude on an ellipsoid", "Frames that ride along", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Six ideas, then a short recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l3_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.25)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.3, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.45, 0])
        # 1: M grows evenly with time, nu does not
        c = mid(0)
        o = c + np.array([-1.6, -1.3, 0])
        ax = VGroup(Line(o, o + np.array([3.2, 0, 0]), color=GREY_B, stroke_width=4),
                    Line(o, o + np.array([0, 2.7, 0]), color=GREY_B, stroke_width=4))
        ts = np.linspace(0, 1, 60)
        e = 0.6
        Ms = 2 * np.pi * ts
        Es = Ms.copy()
        for _ in range(30):
            Es = Es - (Es - e * np.sin(Es) - Ms) / (1 - e * np.cos(Es))
        nus = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(Es / 2), np.sqrt(1 - e) * np.cos(Es / 2))
        nus = np.unwrap(nus)
        mline = polyline([o + np.array([3.0 * s, 2.5 * m / (2 * np.pi), 0]) for s, m in zip(ts, Ms)], WHITE, 5)
        nline = polyline([o + np.array([3.0 * s, 2.5 * n / (2 * np.pi), 0]) for s, n in zip(ts, nus)], ECEF_C, 5)
        lab = VGroup(MathTex("M", font_size=MS, color=WHITE).move_to(o + np.array([2.55, 2.35, 0])),
                     MathTex(r"\nu", font_size=MS, color=ECEF_C).move_to(o + np.array([0.35, 2.2, 0])))
        out.append(VGroup(ax, mline, nline, lab, cap(0, MathTex(r"M = n\,(t - t_p)", font_size=MS))))
        # 2: Kepler's equation, solved by Newton
        c = mid(1)
        o = c + np.array([-1.5, -1.3, 0])
        e = 0.7
        Ev = np.linspace(0, np.pi, 60)
        curve = polyline([o + np.array([3.0 * x / np.pi, 2.5 * (x - e * np.sin(x)) / np.pi, 0]) for x in Ev], WHITE, 5)
        Mv = 1.2
        hl = dashed(o + np.array([0, 2.5 * Mv / np.pi, 0]), o + np.array([3.0, 2.5 * Mv / np.pi, 0]), YELLOW)
        Es_ = Mv
        for _ in range(30):
            Es_ = Es_ - (Es_ - e * np.sin(Es_) - Mv) / (1 - e * np.cos(Es_))
        root = Dot(o + np.array([3.0 * Es_ / np.pi, 2.5 * Mv / np.pi, 0]), radius=0.11, color=YELLOW)
        ax2 = VGroup(Line(o, o + np.array([3.1, 0, 0]), color=GREY_B, stroke_width=4),
                     Line(o, o + np.array([0, 2.7, 0]), color=GREY_B, stroke_width=4))
        out.append(VGroup(ax2, curve, hl, root, cap(1, MathTex(r"M = E - e\sin E", font_size=MS))))
        # 3: f and g
        c = mid(2)
        F = c + np.array([-1.3, -1.2, 0])
        r0 = np.array([2.0, 0.3, 0])
        v0 = np.array([-0.4, 1.0, 0])
        fco, gco = 0.55, 1.6
        rn = fco * r0 + gco * v0
        g = VGroup(Dot(F, radius=0.12, color=ECEF_C), ok(arrow2(F, F + r0, WHITE, 6, 0.2)),
                   ok(arrow2(F + r0, F + r0 + v0, YELLOW, 6, 0.2)),
                   dashed(F + fco * r0, F + rn, GREY_B), ok(arrow2(F, F + rn, ECEF_C, 6, 0.2)))
        out.append(VGroup(g, cap(2, MathTex(r"\mathbf r = f\,\mathbf r_0 + g\,\mathbf v_0", font_size=MS))))
        return out

    # ==================================================================
    # 1 · Which clock?
    # ==================================================================
    def ch_clocks(self):
        hd = self.heading("1 · Which clock?")
        th = 40.0
        pic = self.top_view(th, eci=True)
        arc = angle_arc(self.EC, 0.75, 0, th, GRW)
        q = VGroup(MathTex(r"\theta", font_size=MT, color=GRW).move_to(self.EC + 1.15 * dirv(20)),
                   MathTex(r"?", font_size=MT, color=GRW).move_to(self.EC + (self.ER + 0.4) * dirv(20)))
        clocks = VGroup(*[Text(s, font_size=TX, color=c) for s, c in
                          (("TAI · atomic", WHITE), ("UTC · civil clocks", WHITE), ("UT1 · the Earth's turn", ECEF_C))]
                        ).arrange(DOWN, aligned_edge=LEFT, buff=0.5).move_to([RX, 0.2, 0])
        boxes = VGroup(*[SurroundingRectangle(cl, color=GREY_B, buff=0.15, stroke_width=4) for cl in clocks])
        txt = "You want the Earth's angle at some instant. Which clock should you read?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(hd), FadeIn(pic)], rt=1.0)
            self.seq(t, [([Create(arc), FadeIn(q)], 1.0), (LaggedStart(*[FadeIn(VGroup(b, c)) for b, c in
                                                                         zip(boxes, clocks)], lag_ratio=0.4), 1.6)])
        self.wait(PAUSE)

        # TAI and TT: one fixed offset
        yA, yB = 1.6, 0.2
        bars = VGroup()
        for y, name, col in ((yA, "TAI", WHITE), (yB, "TT", ECEF_C)):
            bars.add(Line([-4.6, y, 0], [5.6, y, 0], color=col, stroke_width=5))
            bars.add(Text(name, font_size=TX, color=col).move_to([-5.5, y, 0]))
            for k in range(6):
                xk = -4.2 + 1.9 * k + (0.0 if name == "TAI" else 0.9)
                if xk > 5.5:
                    continue
                bars.add(Line([xk, y - 0.13, 0], [xk, y + 0.13, 0], color=col, stroke_width=4))
        for m in bars:
            if isinstance(m, Line):
                m.audit_ok = True
        offs = VGroup(*[ok(arrow2([-4.2 + 1.9 * k, yA - 0.2, 0], [-3.3 + 1.9 * k, yB + 0.2, 0], YELLOW, 5, 0.18))
                        for k in range(5)])
        f_tt = MathTex(r"\mathrm{TT} = \mathrm{TAI} + 32.184\ \mathrm{s}", font_size=MT, color=WHITE).move_to([0.5, -1.3, 0])
        eph = Text("the time scale of geocentric ephemerides", font_size=TX, color=GREY_B).move_to([0.5, -2.35, 0])
        txt = ("Atomic clocks give TAI, international atomic time. Terrestrial time, TT, is TAI plus thirty two point "
               "one eight four seconds, a fixed offset. It is the time scale of geocentric ephemerides.")
        with self.S(txt, cite="Vallado §3.5.3–3.5.4, p. 190, Eq. (3-49)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(bars[:8])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(bars[8:]), run_time=1.0)
            self.play(LaggedStart(*[GrowArrow(a) for a in offs], lag_ratio=0.2), Write(f_tt), run_time=1.8)
            self.at(t, T[2][0])
            self.play(FadeIn(eph), run_time=1.0)

        # UT1 - UTC: Vallado Table 3-4
        ox, oy, wx, hy = -4.7, -0.55, 10.6, 1.75       # origin; x: 1987..2010, y: -1..1 s
        X = lambda yr: ox + (yr - 1987) / 23 * wx
        Y = lambda s: oy + s * hy
        axes = VGroup(ok(Line([X(1987), Y(0), 0], [X(2010), Y(0), 0], color=GREY_B, stroke_width=4)),
                      ok(Line([X(1987), Y(-1), 0], [X(1987), Y(1), 0], color=GREY_B, stroke_width=4)))
        band = VGroup(dashed([X(1987), Y(0.9), 0], [X(2010), Y(0.9), 0], YELLOW),
                      dashed([X(1987), Y(-0.9), 0], [X(2010), Y(-0.9), 0], YELLOW))
        bl = VGroup(MathTex(r"+0.9\ \mathrm s", font_size=MS, color=YELLOW).next_to([X(2010), Y(0.9), 0], UP, buff=0.12)
                    .align_to([CX1 - 0.1, 0, 0], RIGHT),
                    MathTex(r"-0.9\ \mathrm s", font_size=MS, color=YELLOW).next_to([X(2010), Y(-0.9), 0], DOWN, buff=0.12)
                    .align_to([CX1 - 0.1, 0, 0], RIGHT))
        dots = VGroup(*[Dot([X(yr), Y(v), 0], radius=0.09, color=ECEF_C) for yr, v in DUT1])
        ylab = Text("UT1 − UTC", font_size=TX, color=ECEF_C).move_to([-2.6, 2.45, 0])
        xl = VGroup(Text("1990", font_size=TS, color=GREY_B).move_to([X(1990), Y(-1) - 0.35, 0]),
                    Text("2000", font_size=TS, color=GREY_B).move_to([X(2000), Y(-1) - 0.35, 0]))
        src = Text("values from Vallado, Table 3-4", font_size=TS, color=GREY_B).move_to([2.9, 2.45, 0])
        txt = ("UT one is time read from the Earth's actual rotation, so the Earth's angle runs on UT one. That rotation "
               "is irregular. UTC counts atomic seconds, and leap seconds keep it within zero point nine seconds of UT one.")
        with self.S(txt, cite="Vallado §3.5, p. 175; §3.5.1, pp. 179–180, 188; Table 3-4, p. 191") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(axes), FadeIn(ylab), FadeIn(xl)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.08), FadeIn(src), run_time=2.0)
            self.at(t, T[2][0])
            self.play(Create(band), FadeIn(bl), run_time=1.5)

        # the error of UT1 = UTC on the equator
        c = self.EC
        ghost = VGroup(ok(DashedLine(c, c + self.ER * dirv(th + 9), color=WHITE, stroke_width=4)))
        gap_arc = ok(Arc(radius=self.ER + 0.25, start_angle=th * D2R, angle=9 * D2R, arc_center=c, color=RED,
                         stroke_width=8))
        qq = MathTex("?", font_size=MT, color=RED).move_to(c + (self.ER + 0.6) * dirv(th + 4.5))
        legend = VGroup(Text("solid: UT1", font_size=TS, color=GRW), Text("dashed: UTC", font_size=TS, color=WHITE),
                        Text("(gap drawn larger)", font_size=TS, color=GREY_B)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        legend.move_to([RX, 1.6, 0])
        pic2 = self.top_view(th, eci=False)
        txt = "This course uses UTC in place of UT one. How far off can a point on the equator be?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(pic2), FadeIn(ghost), FadeIn(legend)], keep=[hd], rt=1.0)
            self.seq(t, [([Create(gap_arc), FadeIn(qq)], 1.2)])
        self.wait(PAUSE)

        f_err = MathTex(r"0.9\ \mathrm s \times \omega_\oplus \times R_\oplus \approx " + f"{ERR_UT1:.2f}" + r"\ \mathrm{km}",
                        font_size=MS, color=YELLOW)
        f_w = MathTex(r"\omega_\oplus = 7.292115\times10^{-5}\ \mathrm{rad/s}", font_size=MS)
        f_r = MathTex(r"R_\oplus = " + f"{A_WGS:.3f}" + r"\ \mathrm{km}", font_size=MS)
        col = VGroup(f_w, f_r, f_err).arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to([RX + 0.1, -1.2, 0])
        self.fitw(col, RBOX[1] - RBOX[0] - 0.1)
        txt = ("Let's compute it. Zero point nine seconds, times the Earth's rotation rate, times its radius, is about "
               "zero point four kilometres.")
        with self.S(txt, cite="Vallado §3.2, p. 132 (rate); M&C §2.6.3, p. 34 (radius)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(qq), FadeIn(f_w), FadeIn(f_r), run_time=1.2)
            self.at(t, T[1][0] + 1.5)
            self.play(Write(f_err), run_time=1.5)

        with self.key_after(t, "So the Earth's angle needs UT one. UTC is close enough for this course, but not for "
                               "precise work.", cite="Vallado §3.5.2, p. 188 (footnote)") as t:
            self.play(Indicate(pic2[1], color=GRW, scale_factor=1.05), run_time=min(1.5, t.remaining))

    # ==================================================================
    # 2 · Julian dates
    # ==================================================================
    def ch_jd(self):
        hd = self.heading("2 · Julian dates")
        y = 1.3
        line = ok(Line([-6.0, y, 0], [6.2, y, 0], color=WHITE, stroke_width=5))
        ticks = VGroup(*[ok(Line([x, y - 0.15, 0], [x, y + 0.15, 0], color=WHITE, stroke_width=4))
                         for x in np.arange(-5.5, 6.1, 0.55)])
        brk = VGroup(ok(Line([-3.35, y - 0.3, 0], [-3.15, y + 0.3, 0], color=YELLOW, stroke_width=5)),
                     ok(Line([-3.15, y - 0.3, 0], [-2.95, y + 0.3, 0], color=YELLOW, stroke_width=5)))
        z0 = VGroup(Text("day 0", font_size=TX, color=YELLOW), Text("1 Jan 4713 BC, noon", font_size=TS, color=GREY_B)
                    ).arrange(DOWN, buff=0.15).move_to([-4.4, y + 0.85, 0])
        z0.shift(0.0 * UP)
        cnt = Text("days, counted on and on  →", font_size=TX, color=WHITE).move_to([1.6, y + 0.75, 0])
        cal = Text("no months, no leap years", font_size=TX, color=GREY_B).move_to([1.6, y - 0.75, 0])
        dy = -1.6
        day = VGroup(ok(Line([-4.0, dy, 0], [4.0, dy, 0], color=ECEF_C, stroke_width=10)),
                     ok(Line([-4.0, dy - 0.25, 0], [-4.0, dy + 0.25, 0], color=ECEF_C, stroke_width=5)),
                     ok(Line([4.0, dy - 0.25, 0], [4.0, dy + 0.25, 0], color=ECEF_C, stroke_width=5)))
        dl = VGroup(Text("noon", font_size=TX, color=WHITE).move_to([-4.0, dy - 0.6, 0]),
                    Text("noon", font_size=TX, color=WHITE).move_to([4.0, dy - 0.6, 0]),
                    Text("one Julian day", font_size=TX, color=ECEF_C).move_to([0, dy + 0.55, 0]))
        txt = ("Calendars are awkward to compute with. Months differ in length, and leap years add days. A Julian date "
               "is simply a count of days, from noon on the first of January, forty seven thirteen BC. Each Julian day "
               "starts at noon.")
        with self.S(txt, cite="Vallado §3.5.1, pp. 182–184") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd)], rt=0.6)
            self.play(Create(line), FadeIn(ticks), run_time=1.2)
            self.play(FadeIn(cal), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(z0), FadeIn(brk), FadeIn(cnt, shift=0.2 * RIGHT), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(day), FadeIn(dl), run_time=1.2)

        alg1 = MathTex(r"\mathrm{JD} = 367\,Y - \mathrm{INT}\left\{\frac{7\,[\,Y + \mathrm{INT}((M+9)/12)\,]}{4}\right\}",
                       font_size=MS)
        alg2 = MathTex(r"+\; \mathrm{INT}\left(\frac{275\,M}{9}\right) + D + 1\,721\,013.5 +",
                       r"\frac{h + m/60 + s/3600}{24}", font_size=MS)
        alg = VGroup(alg1, alg2).arrange(DOWN, aligned_edge=RIGHT, buff=0.35)
        self.fitw(alg, CX1 - CX0 - 0.3)
        alg.move_to([0, 0.9, 0])
        valid = VGroup(Text("valid 1 March 1900 to 28 February 2100", font_size=TS, color=GREY_B),
                       Text("INT drops the fraction", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.25)
        valid.move_to([0, -1.35, 0])
        frac = SurroundingRectangle(alg2[1], color=YELLOW, buff=0.1, stroke_width=4)
        txt = ("For dates between nineteen hundred and twenty one hundred, Vallado's algorithm fourteen does it in one "
               "line. INT means you drop the fraction. The time of day is added as a fraction.")
        with self.S(txt, cite="Vallado §3.5.1, pp. 182–183, Algorithm 14") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(alg), FadeIn(valid)], keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(Indicate(alg1, color=WHITE, scale_factor=1.03), run_time=1.2)
            self.at(t, T[2][0])
            self.play(Create(frac), run_time=1.0)

        date = Text("20 March 2026, 2:30 p.m. UT1", font_size=TX, color=WHITE).move_to([-2.9, 2.35, 0])
        hrs = MathTex(r"h = 14.5", font_size=MS, color=YELLOW).move_to([2.0, 2.35, 0])
        notb = MathTex(r"\text{not } 2.5", font_size=MS, color=RED).next_to(hrs, RIGHT, buff=0.5)
        names = [r"367\,Y", r"-\mathrm{INT}\{\dots\}", r"\mathrm{INT}(275M/9)", r"D", r"\text{constant}",
                 r"h/24", r"\mathrm{JD}"]
        vals = ["743\\,542", "-3\\,547", "91", "20", "1\\,721\\,013.5", f"{TERMS[5]:.4f}", "2\\,461\\,120.1042"]
        assert f"{743542 - 3547 + 91 + 20 + 1721013.5 + TERMS[5]:.4f}" == "2461120.1042"
        L = VGroup(*[MathTex(n, font_size=MS, color=GREY_B if k < 6 else YELLOW) for k, n in enumerate(names)])
        V = VGroup(*[MathTex(v, font_size=MS, color=WHITE if k < 6 else YELLOW) for k, v in enumerate(vals)])
        rows = VGroup()
        for k in range(7):
            yk = 1.45 - 0.62 * k - (0.18 if k == 6 else 0)
            L[k].move_to([0, yk, 0]).align_to([-1.0, 0, 0], RIGHT)
            V[k].move_to([0, yk, 0]).align_to([3.6, 0, 0], RIGHT)
            rows.add(VGroup(L[k], V[k]))
        sumline = ok(Line([0.6, -2.12, 0], [3.7, -2.12, 0], color=WHITE, stroke_width=4))
        txt = ("Let's compute one. The twentieth of March, twenty twenty six, at two thirty in the afternoon, UT one. "
               "Careful here. The hour is fourteen point five, not two point five. Vallado calls this probably the most "
               "common error. Add the six terms, and you get about two point four six million days.")
        with self.S(txt, cite="Vallado §3.5.1, p. 184 (probably the most common error)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(date)], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(hrs), run_time=0.8)
            self.play(FadeIn(notb), run_time=0.8)
            self.at(t, T[4][0])
            self.play(LaggedStart(*[FadeIn(rows[k], shift=0.15 * DOWN) for k in range(6)], lag_ratio=0.25), run_time=2.4)
            self.play(Create(sumline), FadeIn(rows[6]), run_time=1.2)

        j2k = MathTex(r"\text{J2000.0} = \mathrm{JD}\ 2\,451\,545.0", font_size=MT)
        j2kd = Text("1 January 2000, noon, TT", font_size=TX, color=GREY_B)
        tf = MathTex(r"T = \frac{\mathrm{JD} - 2\,451\,545.0}{36\,525}", font_size=MT, color=WHITE)
        tv = MathTex(r"T = " + f"{T_EX:.4f}", font_size=MT, color=YELLOW)
        gj = VGroup(j2k, j2kd, tf, tv).arrange(DOWN, buff=0.4).move_to([0, -0.05, 0])
        txt = ("Many formulas count time from the epoch J two thousand. That is Julian date two four five one five four "
               "five point zero, noon terrestrial time, on the first of January two thousand. The unit is the Julian "
               "century, thirty six thousand five hundred twenty five days. For our date, T is about zero point two six.")
        with self.S(txt, cite="Vallado §3.5.1, pp. 183–184, Eq. (3-42)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(j2k)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(j2kd), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Write(tf), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(tv), run_time=1.0)

        # quick check: .5 is midnight
        dy = 0.2
        bar = VGroup(ok(Line([-5.0, dy, 0], [5.0, dy, 0], color=ECEF_C, stroke_width=10)),
                     *[ok(Line([x, dy - 0.3, 0], [x, dy + 0.3, 0], color=ECEF_C, stroke_width=5)) for x in (-5.0, 5.0)])
        lab0 = VGroup(MathTex(r".0", font_size=MT), Text("noon", font_size=TX)).arrange(DOWN, buff=0.2).move_to([-5.0, dy - 1.0, 0])
        lab1 = VGroup(MathTex(r".0", font_size=MT), Text("noon", font_size=TX)).arrange(DOWN, buff=0.2).move_to([5.0, dy - 1.0, 0])
        mid_t = ok(Line([0, dy - 0.3, 0], [0, dy + 0.3, 0], color=YELLOW, stroke_width=6))
        q5 = VGroup(MathTex(r".5", font_size=MT, color=YELLOW), Text("?", font_size=40, color=YELLOW)
                    ).arrange(DOWN, buff=0.2).move_to([0, dy - 1.0, 0])
        ans = Text("midnight", font_size=TX, color=YELLOW).move_to(q5[1])
        moon = VGroup(Circle(radius=0.35, color=WHITE, fill_color=WHITE, fill_opacity=1, stroke_width=4),
                      Circle(radius=0.3, color=BLACK, fill_color="#0b1a2e", fill_opacity=1, stroke_width=0).shift(0.17 * RIGHT + 0.1 * UP)
                      ).move_to([0, dy + 1.0, 0])
        for m in moon:
            m.audit_ok = True
        txt = "Time for a quick check. A Julian date ends in point five. What time of day is it?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(bar), FadeIn(lab0), FadeIn(lab1)], keep=[hd], rt=1.0)
            self.seq(t, [([Create(mid_t), FadeIn(q5)], 1.2)])
        self.wait(QPAUSE)
        txt = "Midnight. A Julian day starts at noon, so point five falls at midnight."
        with self.S(txt, cite="Vallado §3.5.1, pp. 182–183", tone="key") as t:
            self.play(FadeOut(q5[1]), FadeIn(ans), FadeIn(moon), run_time=min(1.5, t.remaining))

    # ==================================================================
    # 3 · The Earth's angle: GMST
    # ==================================================================
    def ch_gmst(self):
        hd = self.heading("3 · The Earth's angle: GMST")
        sun_c = np.array([-4.3, -1.45, 0])
        sun = VGroup(Circle(radius=0.5, color=YELLOW, fill_color=YELLOW, fill_opacity=1, stroke_width=4).move_to(sun_c),
                     Text("Sun", font_size=TX, color=YELLOW).next_to(sun_c, DOWN, buff=0.65))
        sun[0].audit_ok = True
        Ro = 4.4
        a0, a1 = 18.0, 44.0                          # exaggerated: about 1 degree per day in reality
        orb = ok(Arc(radius=Ro, start_angle=10 * D2R, angle=50 * D2R, arc_center=sun_c, color=GREY_B, stroke_width=4))
        star_dir = a0                                 # the star lies far away along the first marker direction
        E0 = sun_c + Ro * dirv(a0)
        star = Star(n=5, outer_radius=0.3, inner_radius=0.13, color=WHITE, fill_opacity=1, stroke_width=4).move_to(
            E0 + 5.2 * dirv(star_dir))
        star_lab = Text("a far star", font_size=TS, color=WHITE).next_to(star, DOWN, buff=0.2)
        pos = ValueTracker(a0)
        spin = ValueTracker(a0)                       # direction of the marker on the Earth (deg)

        def earth_now():
            c = sun_c + Ro * dirv(pos.get_value())
            g = VGroup(ok(Circle(radius=0.42, color=ECEF_C, fill_color=EARTH, fill_opacity=1, stroke_width=4).move_to(c)),
                       ok(arrow2(c, c + 1.05 * dirv(spin.get_value()), GRW, 6, 0.2)))
            return g
        earth = always_redraw(earth_now)
        ray0 = dashed(E0, E0 + 4.8 * dirv(star_dir), GREY_B)
        txt = "How long does the Earth take to turn once?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(hd), FadeIn(sun), FadeIn(orb), FadeIn(star), FadeIn(star_lab)], rt=1.0)
            self.add(earth)
            self.seq(t, [(Create(ray0), 1.0)])
        self.wait(PAUSE)

        E1 = sun_c + Ro * dirv(a1)
        ray1 = dashed(E1, E1 + 3.0 * dirv(star_dir), GREY_B)
        sid = VGroup(Text("sidereal day: 23 h 56 min 4 s", font_size=TX, color=WHITE),
                     Text("solar day: 24 h", font_size=TX, color=YELLOW)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        sid.align_to([CX1 - 0.1, 0, 0], RIGHT).move_to([sid.get_center()[0], -1.5, 0])
        txt = ("Against the stars, one turn takes twenty three hours, fifty six minutes and four seconds. That is a "
               "sidereal day. A solar day is twenty four hours.")
        with self.S(txt, cite="Vallado §3.5, p. 176, Fig. 3-21; §3.5.1, p. 180") as t:
            T = self.sent_times(t, txt)
            self.play(pos.animate.set_value(a1), spin.animate.set_value(a0 + 360), run_time=3.0, rate_func=smooth)
            self.play(Create(ray1), run_time=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(sid[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(sid[1]), run_time=1.0)

        extra = always_redraw(lambda: angle_arc(sun_c + Ro * dirv(a1), 0.8, a0, spin.get_value() - 360, RED, 6))
        ex_lab = VGroup(Text("extra turn: about 1° a day", font_size=TS, color=RED),
                        Text("(drawn larger)", font_size=TS, color=RED)).arrange(DOWN, buff=0.2).move_to([3.2, -2.55, 0])
        txt = ("Why the difference? In one day, the Earth also moves about one degree along its orbit. So it must turn "
               "almost one degree extra, to face away from the Sun again.")
        with self.S(txt, cite="Vallado §3.5, p. 176") as t:
            T = self.sent_times(t, txt)
            self.add(extra)
            self.at(t, T[1][0])
            self.play(Indicate(orb, color=WHITE), run_time=1.2)
            self.at(t, T[2][0])
            self.play(spin.animate.set_value(a1 + 360), FadeIn(ex_lab), run_time=2.0)

        # GMST definition
        th = 55.0
        pic = self.top_view(th, eci=True)
        arc = angle_arc(self.EC, 1.25, 0, th, GRW)
        thl = place_label(MathTex(r"\theta_{\mathrm{GMST}}", font_size=MS, color=GRW), self.EC + self.ER * dirv(22),
                          dirv(22), 0.15)
        gwl = Text("Greenwich", font_size=TS, color=GRW).move_to(self.EC + (self.ER + 0.35) * dirv(th) + 1.0 * RIGHT
                                                                + 0.15 * UP)
        eq_l = VGroup(Text("from: ECI x axis,", font_size=TS, color=ECI_C), Text("the mean vernal equinox", font_size=TS, color=ECI_C),
                      Text("to: the Greenwich meridian", font_size=TS, color=GRW)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(eq_l, RBOX[1] - RBOX[0] - 0.4)
        eq_l.move_to([RX, 0.6, 0])
        top_note = Text("seen from above the north pole", font_size=TS, color=GREY_B).move_to([LX + 0.2, -2.75, 0])
        txt = ("This angle has a name. Greenwich mean sidereal time is the angle from the ECI x axis, the mean vernal "
               "equinox, to the Greenwich meridian.")
        with self.S(txt, cite="Vallado §3.5.2, pp. 184–186; M&C §2.6.3, p. 32") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(pic), FadeIn(top_note)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(arc), FadeIn(thl), FadeIn(gwl), run_time=1.5)
            self.play(FadeIn(eq_l), run_time=1.2)

        g1 = MathTex(r"\theta_{\mathrm{GMST}} = 67\,310.548\,41\ \mathrm s", font_size=MS)
        g2 = MathTex(r"+\,(876\,600\cdot 3600 + 8\,640\,184.812\,866)\ \mathrm s\ \, T_{UT1}", font_size=MS)
        g3 = MathTex(r"+\,0.093\,104\ \mathrm s\ \, T_{UT1}^2 \;-\; 6.2\times10^{-6}\ \mathrm s\ \, T_{UT1}^3", font_size=MS)
        gm = VGroup(g1, g2, g3).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        g2.shift(0.6 * RIGHT)
        g3.shift(0.6 * RIGHT)
        self.fitw(gm, CX1 - CX0 - 0.4)
        gm.move_to([0, 1.2, 0])
        red = VGroup(Text("1 · reduce to one day: mod 86 400 s", font_size=TX),
                     Text("2 · divide by 240 to get degrees", font_size=TX)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        red.move_to([0, -1.65, 0])
        txt = ("Vallado gives it as one cubic polynomial in T, in centuries of UT one. The result is in seconds. Reduce it "
               "to one day, eighty six thousand four hundred seconds. Then divide by two hundred forty to get degrees.")
        with self.S(txt, cite="Vallado §3.5.2, p. 188, Eq. (3-47); M&C §2.6.3, p. 34") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(gm)], keep=[hd], rt=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(red[0], shift=0.2 * RIGHT), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(red[1], shift=0.2 * RIGHT), run_time=1.0)

        t0 = MathTex(r"T_{UT1} = 0", font_size=MT, color=YELLOW).move_to([4.6, -0.3, 0])
        txt = "Take T equal to zero. What is left of the formula?"
        with self.S(txt, tone="question") as t:
            self.play(FadeIn(t0), run_time=min(1.0, t.remaining))
        self.wait(PAUSE)

        res = MathTex(r"67\,310.548\ \mathrm s \;\to\; " + f"{TH0:.2f}" + r"^\circ", font_size=MT, color=YELLOW)
        res.move_to([0, -0.3, 0]).align_to([CX0 + 0.4, 0, 0], LEFT)
        txt = ("Only the first term. Sixty seven thousand three hundred ten seconds, which is two hundred eighty point "
               "four six degrees.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(g2.animate.set_opacity(0.25), g3.animate.set_opacity(0.25), FadeOut(red), run_time=1.2)
            self.at(t, T[1][0])
            self.play(Write(res), run_time=1.5)

        # one solar day later
        rot = ValueTracker(TH0)
        c = self.EC
        live = always_redraw(lambda: VGroup(earth_disc(c, self.ER), gw_line(c, self.ER, rot.get_value())))
        ax_i = VGroup(axis(c, self.ER + 1.15, 0, ECI_C, r"\hat{\mathbf x}"), axis(c, self.ER + 0.95, 90, ECI_C, r"\hat{\mathbf y}"))
        n0 = MathTex(r"T = 0:\ \ " + f"{TH0:.2f}" + r"^\circ", font_size=MS)
        n1 = MathTex(r"T = 1/36\,525:\ \ " + f"{TH1:.2f}" + r"^\circ", font_size=MS, color=YELLOW)
        n2 = MathTex(r"\text{turned } " + f"{TURN:.2f}" + r"^\circ", font_size=MS, color=YELLOW)
        nn = VGroup(n0, n1, n2).arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to([RX + 0.2, 0.4, 0])
        txt = ("Now add one solar day. Let's compute it. The angle becomes two hundred eighty one point four five degrees.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(live), FadeIn(ax_i), FadeIn(n0)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(rot.animate.set_value(TH0 + TURN), run_time=3.0, rate_func=smooth)
            self.at(t, T[2][0])
            self.play(FadeIn(n1), run_time=1.0)

        with self.key_after(t, "In one solar day, the Earth turns once, plus almost one degree.",
                            cite="Vallado §3.5, p. 176") as t:
            self.play(FadeIn(n2), run_time=min(1.2, t.remaining))

    # ==================================================================
    # 4 · From ECI to ECEF
    # ==================================================================
    def ch_ecef(self):
        hd = self.heading("4 · From ECI to ECEF")
        c = self.EC
        rot = ValueTracker(30.0)
        eci = VGroup(axis(c, self.ER + 1.15, 0, ECI_C, r"\hat{\mathbf x}"), axis(c, self.ER + 0.95, 90, ECI_C, r"\hat{\mathbf y}"))

        def ecef_now():
            th = rot.get_value()
            return VGroup(earth_disc(c, self.ER), gw_line(c, self.ER, th),
                          axis(c, self.ER + 0.45, th, ECEF_C, r"\hat{\mathbf x}", gap=0.08),
                          axis(c, self.ER + 0.45, th + 90, ECEF_C, r"\hat{\mathbf y}", gap=0.08))
        live = always_redraw(ecef_now)
        lg = VGroup(Text("ECI: axes do not rotate", font_size=TX, color=ECI_C),
                    Text("ECEF: x to Greenwich,", font_size=TX, color=ECEF_C),
                    Text("turns with the Earth", font_size=TX, color=ECEF_C),
                    Text("both: z to the north pole", font_size=TX, color=WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(lg, RBOX[1] - RBOX[0] - 0.4)
        lg.move_to([RX, 0.9, 0])
        txt = ("ECI has its origin at the Earth's centre, and axes that do not rotate. Its z axis points north. ECEF shares "
               "the origin and the z axis. But its x axis passes through Greenwich, and it turns with the Earth.")
        with self.S(txt, cite="Vallado §3.3.2, pp. 151–153; M&C §2.6.3, p. 32") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(live), FadeIn(eci), FadeIn(lg[0])], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(lg[3]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(lg[1]), FadeIn(lg[2]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(rot.animate.set_value(TH0), run_time=max(1.5, min(4.0, t.remaining - 0.3)), rate_func=smooth)

        fr = MathTex(r"\mathbf r_{ECEF} = R_3(\theta_{\mathrm{GMST}})\,\mathbf r_{ECI}", font_size=MS)
        mat = MathTex(r"R_3(\theta) = \left[\begin{array}{rrr} \cos\theta & \sin\theta & 0 \\ -\sin\theta & \cos\theta & 0"
                      r"\\ 0 & 0 & 1\end{array}\right]", font_size=MS)
        grp = VGroup(fr, mat).arrange(DOWN, buff=0.5)
        self.fitw(grp, RBOX[1] - RBOX[0] - 0.15)
        grp.move_to([RX + 0.1, 0.2, 0])
        txt = ("So one rotation about z, by the GMST angle, connects the two. It is the passive R three from Module one.")
        with self.S(txt, cite="M&C §2.6.3, p. 32, Eq. (2.67)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(fr)], keep=[hd, live, eci], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(mat), run_time=1.2)

        # worked example at T = 0
        s = (self.ER + 0.3) / R_ECI[0]               # sketch scale: 7000 km drawn just outside the rim
        P = c + s * R_ECI[0] * RIGHT
        sat = Dot(P, radius=0.13, color=WHITE)
        sat_l = MathTex(r"\mathbf r", font_size=MS, color=WHITE).next_to(P, DOWN, buff=0.25)
        fx = c + s * R_ECEF[0] * dirv(TH0)
        fy = c + s * R_ECEF[1] * dirv(TH0 + 90)
        proj = VGroup(dashed(P, fx, ECEF_C), dashed(P, fy, ECEF_C))
        cv_i = MathTex(r"\mathbf r_{ECI} = \left[\begin{array}{r} 7000.0 \\ 0.0 \\ 0.0 \end{array}\right]", font_size=MS)
        cv_e = MathTex(r"\mathbf r_{ECEF} = \left[\begin{array}{r}" + r" \\ ".join(f"{v:.1f}" for v in R_ECEF + 0.0)
                       + r"\end{array}\right]", font_size=MS, color=YELLOW)
        km = Text("km", font_size=TX, color=GREY_B)
        cvs = VGroup(cv_i, cv_e).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.fitw(cvs, RBOX[1] - RBOX[0] - 0.9)
        cvs.move_to([RX - 0.2, 0.0, 0])
        km.next_to(cv_e, RIGHT, buff=0.25)
        txt = ("Let's compute it, at T equal to zero. A satellite sits seven thousand kilometres out, on the ECI x axis. "
               "In ECEF, most of it now lies along y. The point did not move. The Earth turned under it, so the same point "
               "has new numbers.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(cv_i), FadeIn(sat), FadeIn(sat_l)], keep=[hd, live, eci], rt=1.0)
            self.at(t, T[2][0])
            self.play(Create(proj), FadeIn(cv_e), FadeIn(km), run_time=2.0)
            self.at(t, T[3][0])
            self.play(Indicate(sat, color=WHITE, scale_factor=1.6), run_time=1.2)

        # what the simple model leaves out: Vallado Eq. (3-57), Fig. 3-26
        chain = MathTex(r"\mathbf r_{GCRF} =", r"[P]", r"\,[N]", r"\,[R]", r"\,[W]", r"\ \mathbf r_{ITRF}", font_size=MT)
        chain.move_to([0, 1.9, 0])
        names = VGroup(Text("precession", font_size=TS), Text("nutation", font_size=TS),
                       Text("sidereal rotation", font_size=TS, color=YELLOW), Text("polar motion", font_size=TS))
        names.arrange(RIGHT, buff=0.6).move_to([0, -0.2, 0])
        self.fitw(names, CX1 - CX0 - 0.3)
        leads = VGroup(*[ok(Line(chain[k + 1].get_bottom() + 0.1 * DOWN, names[k].get_top() + 0.1 * UP,
                                 color=YELLOW if k == 2 else GREY_B, stroke_width=4)) for k in range(4)])
        keep_box = SurroundingRectangle(chain[3], color=YELLOW, buff=0.08, stroke_width=4)
        ours = Text("we keep a simplified [R]: the mean angle GMST", font_size=TS, color=YELLOW).move_to([0, -1.4, 0])
        txt = ("This simple model leaves things out. The full chain has four rotations. Precession, nutation, sidereal "
               "rotation and polar motion. We keep only a simplified sidereal rotation, by the mean angle GMST.")
        with self.S(txt, cite="Vallado §3.7, p. 204, Eq. (3-57); p. 208, Fig. 3-26") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(chain)], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.play(LaggedStart(*[FadeIn(VGroup(l_, n_)) for l_, n_ in zip(leads, names)], lag_ratio=0.4), run_time=2.0)
            self.at(t, T[3][0])
            self.play(Create(keep_box), FadeIn(ours), run_time=1.0)

        # side-view sketch: precession cone, nutation wobble, polar motion
        sc = np.array([-3.6, -1.2, 0])
        earth_s = ok(Circle(radius=1.1, color=ECEF_C, fill_color=EARTH, fill_opacity=1, stroke_width=4).move_to(sc))
        tilt = 23.5
        top = sc + 2.3 * dirv(90 - tilt)
        axis_l = ok(Line(sc - 1.3 * dirv(90 - tilt), top, color=WHITE, stroke_width=5))
        cone_c = sc + 2.3 * np.cos(tilt * D2R) * UP
        rr = 2.3 * np.sin(tilt * D2R)
        cone = ok(Ellipse(width=2 * rr, height=0.45, color=YELLOW, stroke_width=5).move_to(cone_c))
        wob = polyline([cone_c + np.array([rr * np.cos(u), 0.225 * np.sin(u), 0]) +
                        0.09 * np.array([np.cos(u * 18), np.sin(u * 18), 0]) for u in np.linspace(0.3, 1.7, 120)], RED, 4)
        cap = Text("sketch, angles drawn larger", font_size=TS, color=GREY_B).move_to([-3.6, -2.85, 0])
        items = VGroup(
            VGroup(Text("precession", font_size=TX, color=YELLOW), MathTex(r"\approx 50''\ \text{per year}", font_size=MS)),
            VGroup(Text("nutation", font_size=TX, color=RED), MathTex(r"\text{up to} \approx 17''", font_size=MS)),
            VGroup(Text("polar motion", font_size=TX, color=WHITE), MathTex(r"\text{tenths of }1''", font_size=MS)),
            VGroup(MathTex(r"0.1'' \approx 3\ \mathrm m \text{ on the ground}", font_size=MS, color=GREY_B)))
        for it in items:
            it.arrange(RIGHT, buff=0.35)
        items.arrange(DOWN, aligned_edge=LEFT, buff=0.42)
        self.fitw(items, RBOX[1] - RBOX[0] - 0.4)
        items.move_to([RX, 0.4, 0])
        txt = ("The Earth's axis precesses, about fifty arcseconds a year. Nutation adds wobbles of up to about seventeen "
               "arcseconds. And the pole wanders on the crust by a few tenths of an arcsecond. A tenth is about three "
               "metres on the ground.")
        with self.S(txt, cite="Vallado §3.7, p. 206 (precession), p. 207 (nutation), p. 209, Table 3-5 (polar motion)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(earth_s), FadeIn(axis_l), FadeIn(cap)], keep=[hd], rt=1.0)
            self.play(Create(cone), FadeIn(items[0]), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Create(wob), FadeIn(items[1]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(items[2]), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(items[3]), run_time=1.0)

        q = VGroup(Text("J2000 positions,", font_size=TX, color=YELLOW),
                   Text("25 years later?", font_size=TX, color=YELLOW)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        q.move_to([RX, -2.45, 0])
        txt = "Use this model on J two thousand positions, twenty five years later. How far off is a low orbit?"
        with self.S(txt, tone="question") as t:
            self.play(items.animate.shift(0.5 * UP), FadeIn(q), run_time=min(1.2, t.remaining))
        self.wait(PAUSE)

        p1 = MathTex(r"50'' \times 25 \approx " + f"{PREC_DEG:.2f}" + r"^\circ", font_size=MS, color=YELLOW)
        p2 = MathTex(f"{PREC_DEG:.2f}" + r"^\circ \text{ at } 7000\ \mathrm{km} \approx " + f"{PREC_KM:.0f}" + r"\ \mathrm{km}",
                     font_size=MS, color=YELLOW)
        pp = VGroup(p1, p2).arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to([RX + 0.1, 0.1, 0])
        self.fitw(pp, RBOX[1] - RBOX[0] - 0.1)
        txt = ("Let's compute it. Fifty arcseconds a year, for twenty five years, is about zero point three five degrees. "
               "At seven thousand kilometres, that is about forty two kilometres. Fine for learning. Highly accurate "
               "work needs the full chain.")
        with self.S(txt, cite="Vallado §3.7, p. 205 (highly accurate work)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(items), FadeOut(q), FadeIn(p1), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(p2), run_time=1.2)

        # velocity: transport theorem
        pic = VGroup(earth_disc(c, self.ER), gw_line(c, self.ER, 0.0),
                     axis(c, self.ER + 1.15, 0, ECI_C, r"\hat{\mathbf x}"), axis(c, self.ER + 0.95, 90, ECI_C, r"\hat{\mathbf y}"))
        pt = Dot(c + self.ER * RIGHT, radius=0.13, color=WHITE)
        wz = out_sym(c + np.array([-1.6, 1.35, 0]), color=ECEF_C)
        wl = MathTex(r"\boldsymbol\omega_\oplus", font_size=MS, color=ECEF_C).next_to(wz, LEFT, buff=0.12)
        tv = MathTex(r"\mathbf v_{ECI} = \mathbf v_{ECEF} + \boldsymbol\omega_\oplus \times \mathbf r", font_size=MT)
        tv.move_to([RX + 0.1, 1.5, 0])
        self.fitw(tv, RBOX[1] - RBOX[0] - 0.1)
        txt = "One more trap. Velocity is not only rotated. ECEF turns at omega, so you add omega cross r."
        with self.S(txt, cite="Vallado §3.4.2, p. 167, Eq. (3-25); §3.2, p. 132") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(pic), FadeIn(wz), FadeIn(wl)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Write(tv), run_time=1.5)

        qtxt = VGroup(Text("a point at rest", font_size=TX, color=WHITE),
                      Text("on the equator", font_size=TX, color=WHITE)).arrange(DOWN, buff=0.2)
        qtxt.move_to([RX, 0.2, 0])
        txt = "Time for a quick check. A point rests on the equator. How fast does it move in ECI?"
        with self.S(txt, tone="question") as t:
            self.play(FadeIn(pt), FadeIn(qtxt), run_time=min(1.2, t.remaining))
        self.wait(QPAUSE)

        varr = ok(arrow2(pt.get_center(), pt.get_center() + 1.6 * UP, VC, 7, 0.26))
        vl = MathTex(r"\omega_\oplus R_\oplus", font_size=MS, color=VC).next_to(varr.get_end(), RIGHT, buff=0.15)
        a1_ = MathTex(r"\mathbf v_{ECEF} = 0", font_size=MS).move_to([RX + 0.1, -0.85, 0])
        a2_ = MathTex(r"|\mathbf v_{ECI}| = \omega_\oplus R_\oplus \approx " + f"{V_EQ:.3f}" + r"\ \mathrm{km/s}",
                      font_size=MS, color=VC).move_to([RX + 0.1, -1.85, 0])
        self.fitw(a2_, RBOX[1] - RBOX[0] - 0.1)
        txt = ("In ECEF, its velocity is zero. In ECI, it moves at omega times the radius, about zero point four seven "
               "kilometres per second.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(a1_), run_time=1.0)
            self.at(t, T[1][0])
            self.play(GrowArrow(varr), FadeIn(vl), FadeIn(a2_), run_time=1.5)

        with self.key_after(t, "Positions take one rotation by GMST. Velocities also need omega cross r.",
                            cite="M&C §2.6.3, p. 32, Eq. (2.67); Vallado §3.4.2, p. 167, Eq. (3-25)") as t:
            self.play(Indicate(tv, color=YELLOW, scale_factor=1.05), run_time=min(1.5, t.remaining))

    # ==================================================================
    # 5 · Latitude on an ellipsoid
    # ==================================================================
    def ch_geodetic(self):
        hd = self.heading("5 · Latitude on an ellipsoid")
        c = np.array([LX + 0.1, -0.45, 0])
        a_, b_ = 3.0, 2.05                              # drawn ellipse: flattening exaggerated
        ell = ok(Ellipse(width=2 * a_, height=2 * b_, color=ECEF_C, fill_color=EARTH, fill_opacity=1, stroke_width=5).move_to(c))
        eqx = dashed(c + (a_ + 0.15) * LEFT, c + (a_ + 0.15) * RIGHT, GREY_B)
        zax = dashed(c + (b_ + 0.08) * DOWN, c + (b_ + 0.25) * UP, GREY_B)
        al = VGroup(ok(Line(c, c + a_ * LEFT, color=WHITE, stroke_width=5)),
                    MathTex("a", font_size=MS).move_to(c + 1.5 * LEFT + 0.3 * UP))
        bl = VGroup(ok(Line(c, c + b_ * DOWN, color=WHITE, stroke_width=5)),
                    MathTex("b", font_size=MS).move_to(c + 1.0 * DOWN + 0.3 * LEFT))
        cap = Text("flattening drawn much larger", font_size=TS, color=GREY_B).move_to([LX + 0.1, -2.85, 0])
        nums = VGroup(MathTex(r"a = " + f"{A_WGS:.3f}" + r"\ \mathrm{km}", font_size=MS),
                      MathTex(r"b = " + f"{B_WGS:.3f}" + r"\ \mathrm{km}", font_size=MS),
                      MathTex(r"f = \frac{a-b}{a} \approx \frac{1}{" + f"{1 / F_WGS:.3f}" + "}", font_size=MS),
                      MathTex(r"e^2 = f\,(2 - f)", font_size=MS)).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        nums.move_to([RX + 0.3, 0.3, 0])
        wgs = Text("WGS-84", font_size=TX, color=YELLOW).next_to(nums, UP, buff=0.4)
        txt = ("The Earth is close to an ellipsoid. WGS eighty four puts the equatorial radius at six thousand three "
               "hundred seventy eight point one three seven kilometres. The polar radius is about twenty one kilometres "
               "shorter.")
        with self.S(txt, cite="M&C §2.6.3, p. 34, Eqs. (2.71), (2.72)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(ell), FadeIn(eqx), FadeIn(zax), FadeIn(cap)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(wgs), Create(al[0]), FadeIn(al[1]), FadeIn(nums[0]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Create(bl[0]), FadeIn(bl[1]), FadeIn(nums[1]), run_time=1.2)
            self.play(FadeIn(nums[2]), FadeIn(nums[3]), run_time=1.2)

        phi = 48.0
        sx, sz = surface_point(phi * D2R, a_, b_)
        P = c + np.array([sx, sz, 0])
        gc = np.degrees(np.arctan2(sz, sx))
        foot = c + np.array([0, sz - sx * np.tan(phi * D2R), 0])            # where the normal meets the z axis
        eq_hit = c + np.array([sx - sz / np.tan(phi * D2R), 0, 0])         # where the normal meets the equator
        nrm = VGroup(ok(Line(eq_hit, P + 0.9 * dirv(phi), color=YELLOW, stroke_width=6)))
        rad = ok(Line(c, P, color=WHITE, stroke_width=6))
        Pd = Dot(P, radius=0.12, color=WHITE)
        a_gd = angle_arc(eq_hit, 0.7, 0, phi, YELLOW, 6)
        a_gc = angle_arc(c, 1.25, 0, gc, WHITE, 6)
        l_gd = MathTex(r"\phi", font_size=MS, color=YELLOW).move_to(eq_hit + 1.0 * dirv(phi / 2) + 0.05 * RIGHT)
        l_gc = MathTex(r"\phi'", font_size=MS, color=WHITE).move_to(c + 1.3 * dirv(gc + 18))
        defs = VGroup(Text("geocentric φ′: angle of r", font_size=TS, color=WHITE),
                      Text("geodetic φ: normal's angle", font_size=TS, color=YELLOW),
                      Text("most maps: geodetic", font_size=TS, color=GREY_B)).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        self.fitw(defs, RBOX[1] - RBOX[0] - 0.4)
        defs.move_to([RX, 0.3, 0])
        txt = ("That creates two latitudes. Geocentric latitude is the angle of the position vector. Geodetic latitude is "
               "the angle of the normal to the ellipsoid, very close to the local vertical. Most maps use geodetic latitude.")
        with self.S(txt, cite="M&C §2.6.3, p. 34; Vallado §3.2.2, p. 134") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(Pd)], keep=[hd, ell, eqx, zax, cap], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(rad), Create(a_gc), FadeIn(l_gc), FadeIn(defs[0]), run_time=1.5)
            self.at(t, T[2][0])
            self.play(Create(nrm), Create(a_gd), FadeIn(l_gd), FadeIn(defs[1]), run_time=1.5)
            self.at(t, T[3][0])
            self.play(FadeIn(defs[2]), run_time=1.0)

        txt = "On the real Earth, how big is the difference?"
        with self.S(txt, tone="question") as t:
            self.play(Indicate(VGroup(l_gd, l_gc), color=YELLOW), run_time=min(1.2, t.remaining))
        self.wait(PAUSE)

        # plot of phi - phi' on WGS-84 (computed numerically above)
        ox, oy, wx, hy = 0.9, -2.2, 5.2, 3.6
        X = lambda p: ox + p / 90 * wx
        Y = lambda d: oy + d / 0.2 * hy
        axes = VGroup(ok(Line([X(0), Y(0), 0], [X(90), Y(0), 0], color=GREY_B, stroke_width=4)),
                      ok(Line([X(0), Y(0), 0], [X(0), Y(0.205), 0], color=GREY_B, stroke_width=4)))
        curve = polyline([[X(p), Y(d), 0] for p, d in zip(LAT_PHI, LAT_D)], YELLOW, 6)
        pk = Dot([X(LAT_PHI[_k]), Y(LAT_D[_k]), 0], radius=0.11, color=YELLOW)
        pk_l = MathTex(f"{LAT_D[_k]:.2f}" + r"^\circ", font_size=MS, color=YELLOW).next_to(pk, UP, buff=0.15)
        xl = VGroup(MathTex(r"0^\circ", font_size=MS).next_to([X(0), Y(0), 0], DOWN, buff=0.15),
                    MathTex(r"45^\circ", font_size=MS).next_to([X(45), Y(0), 0], DOWN, buff=0.15),
                    MathTex(r"90^\circ", font_size=MS).next_to([X(90), Y(0), 0], DOWN, buff=0.15))
        yl = MathTex(r"\phi - \phi'", font_size=MS, color=YELLOW).move_to([X(0) + 0.75, Y(0.205) + 0.1, 0])
        km20 = Text("mix-up: up to about 20 km", font_size=TS, color=WHITE).move_to([LX + 0.1, 2.35, 0])
        km20.add_background_rectangle(color="#0b1a2e", opacity=0.9, buff=0.08)
        txt = ("Let's compute it. The difference is zero at the equator and at both poles. It peaks near forty five "
               "degrees, at zero point one nine degrees. Vallado warns that mixing them up can cost about twenty "
               "kilometres.")
        with self.S(txt, cite="M&C §2.6.3, p. 35 (12 arcmin at most); Vallado §3.4.4, p. 170") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(axes), FadeIn(xl), FadeIn(yl)], keep=[hd, ell, eqx, zax, cap, Pd, rad, nrm, a_gd, a_gc,
                                                                    l_gd, l_gc], rt=1.0)
            self.play(Create(curve), run_time=1.5)
            self.at(t, T[1][0])
            self.play(FadeIn(pk), FadeIn(pk_l), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(km20), run_time=1.0)

        # N and x, y; z is derivation D8
        Nl = ok(Line(foot, P, color=RED, stroke_width=7))
        Nlab = MathTex("N", font_size=MS, color=RED).move_to((foot + P) / 2 + 0.42 * dirv(phi - 90))
        Nlab.add_background_rectangle(color=EARTH, opacity=0.85, buff=0.04)
        fN = MathTex(r"N = \frac{a}{\sqrt{1 - e^2\sin^2\phi}}", font_size=MS, color=RED)
        fx = MathTex(r"x = (N + h)\cos\phi\cos\lambda", font_size=MS)
        fy = MathTex(r"y = (N + h)\cos\phi\sin\lambda", font_size=MS)
        fz = MathTex(r"z = \ ?\quad \text{derivation D8}", font_size=MS, color=YELLOW)
        fs = VGroup(fN, fx, fy, fz).arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to([RX + 0.3, 0.1, 0])
        self.fitw(fs, RBOX[1] - RBOX[0] - 0.1)
        txt = ("To get ECEF from geodetic coordinates, first find N. It is the length of the normal, from the surface down "
               "to the z axis. Then x and y work like a sphere of radius N plus h. The z component is yours. That is "
               "derivation D eight.")
        with self.S(txt, cite="M&C §2.6.3, p. 35, Eqs. (2.73), (2.74a), (2.74b)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(fN)], keep=[hd, ell, eqx, zax, cap, Pd, rad, nrm, a_gd, l_gd], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(Nl), FadeIn(Nlab), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(fx), FadeIn(fy), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(fz), run_time=1.0)

        back = VGroup(Text("ECEF → latitude:", font_size=TX, color=WHITE),
                      Text("Vallado iterates (Alg. 12)", font_size=TX, color=GREY_B),
                      Text("M&C give a closed form", font_size=TX, color=GREY_B),
                      Text("test yours at the poles", font_size=TX, color=YELLOW)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        self.fitw(back, RBOX[1] - RBOX[0] - 0.4)
        back.move_to([RX, 0.1, 0])
        txt = ("The way back, from ECEF to latitude, has no simple formula. Vallado iterates, and Markley and Crassidis "
               "give a closed form. Test yours at the poles.")
        with self.S(txt, cite="Vallado §3.4.4, pp. 170–172, Algorithm 12; M&C §2.6.3, p. 35, Eq. (2.77)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(back[0])], keep=[hd, ell, eqx, zax, cap, Pd, rad, nrm, a_gd, l_gd, Nl, Nlab], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(back[1]), FadeIn(back[2]), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(back[3]), run_time=1.0)

        with self.key_after(t, "Geodetic latitude is the angle of the normal, not the angle of r.",
                            cite="M&C §2.6.3, p. 34") as t:
            self.play(Indicate(VGroup(nrm, a_gd, l_gd), color=YELLOW, scale_factor=1.05), run_time=min(1.5, t.remaining))

    # ==================================================================
    # 6 · Frames that ride along: RIC and LVLH
    # ==================================================================
    def ch_ric(self):
        hd = self.heading("6 · Frames that ride along")
        e = E_RIC
        aa = 2.3
        p = aa * (1 - e * e)
        F = np.array([-1.4, -0.6, 0])                    # focus (Earth); periapsis to the right

        def pt(nu):
            r = p / (1 + e * np.cos(nu))
            return F + r * np.array([np.cos(nu), np.sin(nu), 0])
        orbit = polyline([pt(u) for u in np.linspace(0, 2 * np.pi, 241)], GREY_B, 5)
        earth = ok(Circle(radius=0.32, color=ECEF_C, fill_color=EARTH, fill_opacity=1, stroke_width=4).move_to(F))
        nu = ValueTracker(110 * D2R)

        def triad():
            u = nu.get_value()
            P = pt(u)
            R, I, v = ric_axes(u)
            g = VGroup(ok(arrow2(P, P + 1.0 * R, RC_, 6, 0.22)), ok(arrow2(P, P + 1.0 * I, IC_, 6, 0.22)),
                       out_sym(P + 0.3 * R + 0.45 * (-I), r=0.17, color=CC_), Dot(P, radius=0.11, color=WHITE))
            g.add(place_label(MathTex(r"\hat{\mathbf R}", font_size=MS, color=RC_), P + 1.0 * R, R, 0.08),
                  place_label(MathTex(r"\hat{\mathbf I}", font_size=MS, color=IC_), P + 1.0 * I - 0.25 * R, I, 0.08),
                  MathTex(r"\hat{\mathbf C}", font_size=MS, color=CC_).move_to(P + 0.3 * R + 0.95 * (-I)))
            return g
        tri = always_redraw(triad)
        uses = VGroup(Text("relative motion", font_size=TX), Text("orbit errors", font_size=TX)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([3.7, 1.4, 0])
        txt = ("Last idea. For relative motion, and to describe orbit errors, you want axes that ride with the satellite.")
        with self.S(txt, cite="Vallado §3.3.3, pp. 155–156") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(orbit), FadeIn(earth)], rt=1.0)
            self.add(tri)
            self.play(nu.animate.set_value(150 * D2R), FadeIn(uses), run_time=2.0, rate_func=smooth)

        fR = MathTex(r"\hat{\mathbf R} = \mathbf r / r", font_size=MS, color=RC_)
        fC = MathTex(r"\hat{\mathbf C} = \mathbf h / h", font_size=MS, color=CC_)
        fI = MathTex(r"\hat{\mathbf I} = \hat{\mathbf C} \times \hat{\mathbf R}", font_size=MS, color=IC_)
        rsw = Text("Vallado calls it RSW", font_size=TS, color=GREY_B)
        fr = VGroup(fR, fC, fI, rsw).arrange(DOWN, aligned_edge=LEFT, buff=0.32)
        self.fitw(fr, 5.4)
        fr.move_to([3.7, 1.0, 0])
        txt = ("The RIC frame does this. R points along the position vector. C points along the angular momentum, "
               "normal to the orbit. And I completes the set, C cross R. Vallado calls this frame RSW.")
        with self.S(txt, cite="Vallado §3.3.3, pp. 155–157, Fig. 3-15") as t:
            T = self.sent_times(t, txt)
            self.swap([], keep=[hd, orbit, earth, tri], rt=0.6)
            self.at(t, T[1][0])
            self.play(FadeIn(fR), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(fC), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(fI), run_time=1.0)
            self.at(t, T[4][0])
            self.play(FadeIn(rsw), run_time=0.8)

        txt = "Is I always along the velocity?"
        with self.S(txt, tone="question") as t:
            self.play(Indicate(fI, color=IC_, scale_factor=1.08), run_time=min(1.2, t.remaining))
        self.wait(PAUSE)

        def vel():
            u = nu.get_value()
            P = pt(u)
            R, I, v = ric_axes(u)
            g = VGroup(ok(arrow2(P, P + 1.25 * v, VC, 6, 0.22)))
            g.add(place_label(MathTex(r"\mathbf v", font_size=MS, color=VC), P + 1.25 * v + 0.25 * R, v, 0.1))
            return g
        vv = always_redraw(vel)
        rule = VGroup(Text("I along v only:", font_size=TX, color=WHITE),
                      Text("circular orbits,", font_size=TX, color=GREY_B),
                      Text("periapsis and apoapsis", font_size=TX, color=GREY_B)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        self.fitw(rule, 5.4)
        rule.move_to([3.7, -2.0, 0])
        txt = ("No. Only on a circular orbit, and at periapsis and apoapsis. Elsewhere, the velocity leans away from I.")
        with self.S(txt, cite="Vallado §3.3.3, p. 156") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(vv), run_time=0.8)
            self.add(vv)
            self.play(nu.animate.set_value(180 * D2R), run_time=2.0, rate_func=smooth)
            self.play(FadeIn(rule), run_time=0.8)
            self.play(nu.animate.set_value(360 * D2R), run_time=max(2.0, t.remaining - 0.5), rate_func=smooth)

        # LVLH (M&C Eq. 2.78)
        def lvlh():
            u = nu.get_value()
            P = pt(u)
            R, I, v = ric_axes(u)
            g = VGroup(ok(arrow2(P, P - 1.0 * R, LV, 6, 0.22)), ok(arrow2(P, P + 1.0 * I, LV, 6, 0.22)),
                       in_sym(P + 0.45 * R + 0.55 * I, r=0.17, color=LV), Dot(P, radius=0.11, color=WHITE))
            g.add(place_label(MathTex(r"\hat{\mathbf z}", font_size=MS, color=LV), P - 1.0 * R, -R, 0.08),
                  place_label(MathTex(r"\hat{\mathbf x}", font_size=MS, color=LV), P + 1.0 * I, I, 0.08),
                  MathTex(r"\hat{\mathbf y}", font_size=MS, color=LV).move_to(P + 0.45 * R + 0.55 * I + 0.45 * R))
            return g
        lv = always_redraw(lvlh)
        fz = MathTex(r"\hat{\mathbf z} = -\hat{\mathbf R}", font_size=MS, color=LV)
        fy = MathTex(r"\hat{\mathbf y} = -\hat{\mathbf C}", font_size=MS, color=LV)
        fx = MathTex(r"\hat{\mathbf x} = \hat{\mathbf y} \times \hat{\mathbf z}", font_size=MS, color=LV)
        mc = Text("LVLH as in M&C", font_size=TX, color=LV)
        warn = VGroup(Text("others differ:", font_size=TX, color=YELLOW),
                      Text("write yours down", font_size=TX, color=YELLOW)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        fl = VGroup(mc, fz, fy, fx, warn).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        fl.move_to([3.7, 0.1, 0])
        txt = ("LVLH is the trap. Markley and Crassidis point z at the Earth's centre, and y against the orbit normal. "
               "x completes the set. Other groups define LVLH differently, so always write down which one you mean.")
        with self.S(txt, cite="M&C §2.6.4, p. 36, Eq. (2.78); Vallado §3.3.3, pp. 156–157") as t:
            T = self.sent_times(t, txt)
            nu.set_value(120 * D2R)
            self.swap([FadeIn(lv), FadeIn(mc)], keep=[hd, orbit, earth], rt=1.0)
            self.add(lv)
            self.at(t, T[1][0])
            self.play(FadeIn(fz), FadeIn(fy), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(fx), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(warn), run_time=1.0)

        # quick check: the rows of the matrix
        mtx = MathTex(r"\left[\begin{array}{c} \hat{\mathbf R}^T \\ \hat{\mathbf I}^T \\ \hat{\mathbf C}^T \end{array}\right]"
                      r"\mathbf r_{ECI}", font_size=MT)
        mtx.move_to([2.9, 0.6, 0])
        qm = MathTex(r"= \ ?", font_size=MT, color=YELLOW).next_to(mtx, RIGHT, buff=0.3)
        txt = ("Time for a quick check. Write R, I and C in ECI, as the rows of a matrix. What does that matrix do?")
        with self.S(txt, tone="question") as t:
            nu.set_value(140 * D2R)
            tri2 = always_redraw(triad)
            self.swap([FadeIn(tri2), FadeIn(mtx), FadeIn(qm)], keep=[hd, orbit, earth], rt=1.0)
            self.add(tri2)
        self.wait(QPAUSE)
        ans = MathTex(r"= \mathbf r_{RIC}", font_size=MT, color=YELLOW).next_to(mtx, RIGHT, buff=0.3)
        note = Text("rows: RIC axes in ECI", font_size=TX, color=WHITE).move_to([3.7, -1.0, 0])
        txt = "So ECI components go in, and RIC components come out. Each row is one axis of the frame, just as in Module one."
        with self.S(txt, cite="M&C §2.6.4, p. 36, Eq. (2.79)", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(FadeOut(qm), FadeIn(ans), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(note), run_time=1.0)

    # ==================================================================
    # Recap
    # ==================================================================
    def thumbs(self):
        cw = (CX1 - CX0) / 2
        ch = (CY1 - CY0) / 2
        cells = [(CX0 + cw * (i % 2), CY1 - ch * (i // 2 + 1)) for i in range(4)]
        out = []

        def cap(i, mob):
            x0, y0 = cells[i]
            self.fitw(mob, cw - 0.3)
            return mob.move_to([x0 + cw / 2, y0 + 0.35, 0])

        def mid(i):
            x0, y0 = cells[i]
            return np.array([x0 + cw / 2, y0 + 0.75 + (ch - 0.85) / 2, 0])
        # 1: clocks and the Julian day
        m = mid(0)
        bar = VGroup(ok(Line(m + 2.2 * LEFT, m + 2.2 * RIGHT, color=ECEF_C, stroke_width=8)),
                     ok(Line(m + 2.2 * LEFT + 0.2 * DOWN, m + 2.2 * LEFT + 0.2 * UP, color=ECEF_C, stroke_width=5)),
                     ok(Line(m + 2.2 * RIGHT + 0.2 * DOWN, m + 2.2 * RIGHT + 0.2 * UP, color=ECEF_C, stroke_width=5)),
                     ok(Line(m + 0.2 * DOWN, m + 0.2 * UP, color=YELLOW, stroke_width=5)),
                     MathTex(r".0", font_size=MS).move_to(m + 2.2 * LEFT + 0.55 * DOWN),
                     MathTex(r".5", font_size=MS, color=YELLOW).move_to(m + 0.55 * DOWN),
                     Text("one Julian day", font_size=TS, color=ECEF_C).move_to(m + 0.75 * UP))
        out.append(VGroup(bar, cap(0, Text("a Julian day starts at noon", font_size=TS))))
        # 2: GMST rotation
        m = mid(1) + 0.15 * DOWN
        R = 0.85
        g = VGroup(earth_disc(m, R), gw_line(m, R, 60), axis(m, R + 0.75, 0, ECI_C, r"\hat{\mathbf x}"),
                   angle_arc(m, 0.45, 0, 60, GRW))
        out.append(VGroup(g, cap(1, MathTex(r"\mathbf r_{ECEF} = R_3(\theta_{\mathrm{GMST}})\,\mathbf r_{ECI}", font_size=MS))))
        # 3: geodetic latitude
        m = mid(2)
        a_, b_ = 1.6, 1.05
        ell = ok(Ellipse(width=2 * a_, height=2 * b_, color=ECEF_C, fill_color=EARTH, fill_opacity=1, stroke_width=4).move_to(m))
        sx, sz = surface_point(50 * D2R, a_, b_)
        P = m + np.array([sx, sz, 0])
        hit = m + np.array([sx - sz / np.tan(50 * D2R), 0, 0])
        g = VGroup(ell, dashed(m + (a_ + 0.2) * LEFT, m + (a_ + 0.2) * RIGHT, GREY_B),
                   ok(Line(hit, P + 0.5 * dirv(50), color=YELLOW, stroke_width=5)), Dot(P, radius=0.09, color=WHITE),
                   angle_arc(hit, 0.4, 0, 50, YELLOW, 5))
        out.append(VGroup(g, cap(2, Text("geodetic latitude: the normal", font_size=TS))))
        # 4: RIC on an eccentric orbit
        m = mid(3)
        e, aa = 0.5, 0.95
        p = aa * (1 - e * e)
        Fc = m + np.array([0.45, 0, 0])
        pts = [Fc + p / (1 + e * np.cos(u)) * np.array([np.cos(u), np.sin(u), 0]) for u in np.linspace(0, 2 * np.pi, 121)]
        u = 2.6
        Pq = Fc + p / (1 + e * np.cos(u)) * np.array([np.cos(u), np.sin(u), 0])
        R_, I_, v_ = ric_axes(u)
        g = VGroup(polyline(pts, GREY_B, 4), ok(Circle(radius=0.15, color=ECEF_C, fill_color=EARTH, fill_opacity=1,
                                                         stroke_width=4).move_to(Fc)),
                   ok(arrow2(Pq, Pq + 0.7 * R_, RC_, 5, 0.18)), ok(arrow2(Pq, Pq + 0.7 * I_, IC_, 5, 0.18)),
                   ok(arrow2(Pq, Pq + 0.95 * v_, VC, 5, 0.18)), Dot(Pq, radius=0.08, color=WHITE))
        out.append(VGroup(g, cap(3, Text("RIC rides along · LVLH varies", font_size=TS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the six ideas again, in four pictures.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("The Earth's angle runs on UT one, and a Julian day starts at noon. GMST then turns ECI into ECEF, with one "
               "rotation about z. Geodetic latitude follows the normal of the ellipsoid. RIC rides with the satellite, "
               "and LVLH needs a stated convention.")
        with self.S(txt, cite="Vallado §3.5.1, pp. 179–183; M&C §2.6.3, pp. 32–34; §2.6.4, p. 36; Vallado §3.3.3, "
                    "pp. 156–157", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][0], color=WHITE, scale_factor=1.05), run_time=0.9)
            for k in (1, 2, 3):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=YELLOW),
                     Text("nine functions  ·  D8  ·  gnclab check m03.L4", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.45).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        with self.S("Next, open the lesson notebook. Write the nine functions, and run the lesson check. Then derive "
                    "D eight on paper.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
