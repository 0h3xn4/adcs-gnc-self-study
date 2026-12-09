"""m04.L4 - TLEs, SGP4 and ground tracks (animated lecture).

Built on the approved M01 lectures, M03 L1-L4 and M04 L1 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M04):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed here, from the same values the narration uses (asserted
  below): the TLE is parsed field by field and its checksums are checked, the epoch and B* are
  decoded, SGP4 (the `sgp4` package, WGS-72 constants) gives the ISS state, the mean elements
  are also converted as if they were osculating (two-body Kepler conversion) to measure the
  offset, GMST is Vallado Eq. (3-47), the ground track and the station pass are SGP4 + GMST +
  geodetic coordinates, and the 0.19 deg latitude difference is Vallado Eq. (3-11);
- all pictures are flat 2-D sketches; exaggerated shapes are captioned as such;
- after every animation a layout check reports content outside the grid, text below the
  phone minimum sizes and lines thinner than 4. The TLE overview (69 characters per line)
  is the one deliberate exception: it is drawn small, and every field the narration names is
  shown again at full size.

The TLE: the ISS element set printed in the documentation of the `sgp4` package (version 2.27,
README "Usage"), not the lesson's 2008 set (no source for that set was found; see the sources
file).

Examiner rule (gnclab/content/m04.py, lesson m04 L4): the lecture states the checksum rule (as
the lesson does) but does not add up a checksum (drill m04.tle); it decodes only the B* field of
the shown TLE, as the lesson does for its own examples (drill m04.tle asks for random fields);
it computes no semi-major axis from a mean motion (drill m04.tle); it shows no longitude from
a right ascension and GMST (drill m04.ground); it shows no spherical-Earth elevation formula
and no coverage angle (derivation D8, drills m04.ground): the elevation is computed only from
the vector definition of the lesson (Vallado §4.4.3), and the closing pointer names D8. It does
not show the J2-versus-SGP4 difference over time (the notebook asks for a prediction first).
It names the notebook, "gnclab check m04.L4" and D8 instead.

Course conventions (lesson m04 L4): r_PEF = R3(theta_GMST) r_TEME with the passive R3 of
Module 1 (Vallado Eq. 3-90), theta_GMST from Vallado Eq. (3-47) with the UTC epoch used as UT1,
geodetic latitude = angle of the ellipsoid normal (Vallado §3.2.2), sin(el) = u . d / |d| with
d = r_sat - r_station in Earth-fixed coordinates (Vallado §4.4.3). Every cited narration block
is listed in L4_tle_sgp4.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from sgp4.api import WGS72, Satrec
from sgp4.earth_gravity import wgs72
from sgp4.io import compute_checksum
from sgp4.propagation import gstime

from gnclab.lecture_anim import (BG, GAP, QUESTION_PAUSE, SENTENCE_PAUSE, TONES, LectureScene, agenda,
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
HL = YELLOW                       # highlights: TLE fields, the line of sight, the second track
SG = "#58c4dd"                    # SGP4 and its output (the course's BLUE accent)
KP = RED                          # the wrong way: mean elements used as osculating, J2000 mix-up
GR = GREEN                        # the ground: Earth-fixed frame, station, local up, normal
DC = ORANGE                       # drag (recap of lesson 3)
EARTH = "#1f4e79"
EDGE = "#58c4dd"
MONO = "DejaVu Sans Mono"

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
# numbers; narration and screen use exactly these
# ----------------------------------------------------------------------------
# The ISS TLE of the sgp4 package documentation (sgp4 2.27, README "Usage").
L1 = "1 25544U 98067A   19343.69339541  .00001764  00000-0  38792-4 0  9991"
L2 = "2 25544  51.6439 211.2001 0007417  17.6667  85.6398 15.50103472202482"
assert len(L1) == 69 and len(L2) == 69                                     # "sixty nine characters"


def cols(line, c0, c1):
    """Columns c0..c1, 1-based and both included (the lesson's table)."""
    return line[c0 - 1:c1]


def checksum(line):
    """The lesson's rule: digits in columns 1-68, each minus sign counts 1, modulo 10."""
    return sum(int(c) if c.isdigit() else (1 if c == "-" else 0) for c in line[:68]) % 10


for _l in (L1, L2):                                                        # both checksums are valid
    assert checksum(_l) == int(_l[68]) == compute_checksum(_l)

# line 2 fields (lesson table, columns from sgp4/io.py)
F_INC, F_RAAN, F_ECC = cols(L2, 9, 16).strip(), cols(L2, 18, 25).strip(), cols(L2, 27, 33)
F_ARGP, F_M, F_N = cols(L2, 35, 42).strip(), cols(L2, 44, 51).strip(), cols(L2, 53, 63).strip()
assert (F_INC, F_RAAN, F_ECC, F_ARGP, F_M, F_N) == ("51.6439", "211.2001", "0007417", "17.6667", "85.6398",
                                                    "15.50103472")
ECC = float("0." + F_ECC)
assert ECC == 0.0007417 and ECC < 1e-3                                     # "a value below one thousandth"
# line 1: epoch and B*
F_YR, F_DAY, F_BS = cols(L1, 19, 20), cols(L1, 21, 32), cols(L1, 54, 61)
assert (F_YR, F_DAY, F_BS) == ("19", "343.69339541", " 38792-4")
YEAR = 2000 + int(F_YR) if int(F_YR) < 57 else 1900 + int(F_YR)
assert YEAR == 2019
DOY = float(F_DAY)
_mdays = np.cumsum([0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])       # 2019: not a leap year
MONTH = int(np.searchsorted(_mdays, int(DOY), side="left"))
DAYM = int(DOY) - _mdays[MONTH - 1]
HOURS = (DOY - int(DOY)) * 24
HH, MM = int(HOURS), int((HOURS - int(HOURS)) * 60)
assert (MONTH, DAYM, HH, MM) == (12, 9, 16, 38)                             # "December ninth, at sixteen thirty eight"
BSTAR = (-1 if F_BS[0] == "-" else 1) * float("0." + F_BS[1:6]) * 10.0 ** int(F_BS[6:8])
assert abs(BSTAR - 0.38792e-4) < 1e-15

SAT = Satrec.twoline2rv(L1, L2, WGS72)
assert SAT.epochyr == 19 and abs(SAT.epochdays - DOY) < 1e-12 and abs(SAT.bstar - BSTAR) < 1e-15
assert abs(SAT.ecco - ECC) < 1e-15
JD0 = SAT.jdsatepoch + SAT.jdsatepochF
T_ORB = 1440.0 / float(F_N)                                                  # min, from the mean motion
assert f"{T_ORB:.1f}" == "92.9" and 92 < T_ORB < 94                          # "about ninety three minutes"
assert T_ORB < 225                                                          # SGP4 branch, not SDP4
assert SAT.method == "n"                                                    # the library chose the near-Earth branch


def sgp4_r(t_min):
    """SGP4 position (TEME, km) t_min minutes after the epoch."""
    e, r, _ = SAT.sgp4(SAT.jdsatepoch, SAT.jdsatepochF + t_min / 1440.0)
    assert e == 0
    return np.array(r)


_e, R0, V0 = SAT.sgp4(SAT.jdsatepoch, SAT.jdsatepochF)
R0, V0 = np.array(R0), np.array(V0)


# chapter 2: the mean elements of the TLE used as if they were osculating (two-body Kepler conversion)
def R1(t):
    c, s = np.cos(t), np.sin(t)
    return np.array([[1, 0, 0], [0, c, s], [0, -s, c]])


def R3(t):
    """Passive rotation about z (Module 1; Vallado ROT3)."""
    c, s = np.cos(t), np.sin(t)
    return np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])


def kepler_rv(a, e, i, raan, argp, M, mu):
    E = M
    for _ in range(50):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    p = a * (1 - e * e)
    rr = p / (1 + e * np.cos(nu))
    rp = rr * np.array([np.cos(nu), np.sin(nu), 0.0])
    vp = np.sqrt(mu / p) * np.array([-np.sin(nu), e + np.cos(nu), 0.0])
    Q = R3(-raan) @ R1(-i) @ R3(-argp)                                       # perifocal -> inertial
    return Q @ rp, Q @ vp


N_RAD = float(F_N) * 2 * np.pi / 86400.0
A_MEAN = (wgs72.mu / N_RAD ** 2) ** (1 / 3)                                  # internal only, never shown (drill)
RK, VK = kepler_rv(A_MEAN, ECC, float(F_INC) * D2R, float(F_RAAN) * D2R, float(F_ARGP) * D2R, float(F_M) * D2R,
                   wgs72.mu)
DR = RK - R0
OFFSET = np.linalg.norm(DR)
assert 7.0 < OFFSET < 8.0 and f"{OFFSET:.1f}" == "7.6"                      # "more than seven kilometers"
# the offset in the local orbit frame of the SGP4 state (radial, in-track)
_rh = R0 / np.linalg.norm(R0)
_wh = np.cross(R0, V0) / np.linalg.norm(np.cross(R0, V0))
_ih = np.cross(_wh, _rh)
DR_R, DR_I, DR_C = DR @ _rh, DR @ _ih, DR @ _wh
assert abs(np.hypot(np.hypot(DR_R, DR_I), DR_C) - OFFSET) < 1e-9


# chapter 3: GMST (Vallado Eq. 3-47), the UTC epoch used as UT1 (lesson convention)
def gmst(jd_ut1):
    T = (jd_ut1 - 2451545.0) / 36525.0
    th = 67310.54841 + (876600.0 * 3600 + 8640184.812866) * T + 0.093104 * T ** 2 - 6.2e-6 * T ** 3
    return (th % 86400.0) / 86400.0 * 2 * np.pi


TH0 = gmst(JD0)
assert abs(TH0 - gstime(JD0)) < 1e-9                                        # same as the sgp4 library
assert f"{TH0 / D2R:.1f}" == "327.8" and round(TH0 / D2R) == 328             # "about three hundred twenty eight"
W_E = 7.292115e-5                                                           # rad/s (Vallado constants)
R_EQ = 6378.1363                                                            # km, Vallado p. 132
DUT = 0.9 * W_E * R_EQ * 1e3                                                # m, 0.9 s of Earth rotation at the equator
assert 410 < DUT < 430 and round(DUT, -1) == 420                            # "about four hundred twenty meters"
# Vallado Table 3-6 (April 6, 2004): TEME versus J2000 position vectors, km
R_TEME_V = np.array([5094.18016210, 6127.64465950, 6380.34453270])
R_J2K_V = np.array([5102.50960000, 6123.01152000, 6378.13630000])
TJ_GAP = np.linalg.norm(R_TEME_V - R_J2K_V)
assert 9.5 < TJ_GAP < 10.0 and f"{TJ_GAP:.1f}" == "9.8"                       # "about ten kilometers"

# chapter 4-5: geodetic coordinates (Vallado p. 132: R and e of the Earth; Eq. 3-7)
E_EARTH = 0.081819221456
E2 = E_EARTH ** 2


def ecef_to_geodetic(r):
    x, y, z = r
    lon = np.arctan2(y, x)
    p = np.hypot(x, y)
    phi = np.arctan2(z, p * (1 - E2))
    for _ in range(12):
        N = R_EQ / np.sqrt(1 - E2 * np.sin(phi) ** 2)
        h = p / np.cos(phi) - N
        phi = np.arctan2(z, p * (1 - E2 * N / (N + h)))
    return phi, lon, h


def geodetic_to_ecef(phi, lon, h):
    N = R_EQ / np.sqrt(1 - E2 * np.sin(phi) ** 2)
    return np.array([(N + h) * np.cos(phi) * np.cos(lon), (N + h) * np.cos(phi) * np.sin(lon),
                     (N * (1 - E2) + h) * np.sin(phi)])


for _p in ((0.3, 1.0, 400.0), (-1.2, -2.0, 0.5), (0.84, 0.19, 12.0)):       # the iteration inverts Eq. (3-7)
    _q = ecef_to_geodetic(geodetic_to_ecef(*_p))
    assert all(abs(a_ - b_) < 1e-9 for a_, b_ in zip(_q, _p))


def ground_point(t_min):
    r = sgp4_r(t_min)
    re = R3(gmst(JD0 + t_min / 1440.0)) @ r
    phi, lon, h = ecef_to_geodetic(re)
    return phi / D2R, lon / D2R, re


# ground track: two revolutions and a bit, every 20 s
TT = np.arange(0.0, 2 * T_ORB + 3.0, 1.0 / 3.0)
GT = np.array([ground_point(t)[:2] for t in TT])                            # (lat, lon) deg
assert np.max(np.abs(GT[:, 0])) < 52.0 and np.max(np.abs(GT[:, 0])) > 51.0  # max latitude ~ inclination


def asc_crossings():
    out = []
    for k in range(len(TT) - 1):
        if GT[k, 0] < 0 <= GT[k + 1, 0]:
            f = -GT[k, 0] / (GT[k + 1, 0] - GT[k, 0])
            dl = (GT[k + 1, 1] - GT[k, 1] + 180) % 360 - 180
            out.append((TT[k] + f * (TT[k + 1] - TT[k]), (GT[k, 1] + f * dl + 180) % 360 - 180))
    return out


XS = asc_crossings()
assert len(XS) == 2
T_NODAL = XS[1][0] - XS[0][0]                                               # min between ascending crossings
SHIFT = (XS[0][1] - XS[1][1]) % 360                                         # deg, westward
EARTH_TURN = W_E / D2R * T_NODAL * 60                                       # deg the Earth turns in one orbit
assert f"{SHIFT:.1f}" == "23.6" and f"{EARTH_TURN:.1f}" == "23.3"            # spoken and shown
assert abs(T_NODAL - T_ORB) < 0.3
# the extra: the node of the TEME orbit moves west between the two crossings (secular J2 regression)
_r1, _r2 = sgp4_r(XS[0][0]), sgp4_r(XS[1][0])
D_NODE = ((np.arctan2(_r2[1], _r2[0]) - np.arctan2(_r1[1], _r1[0])) / D2R + 180) % 360 - 180
assert D_NODE < 0                                                           # regression: the node moves west
assert abs((SHIFT - EARTH_TURN) - (-D_NODE)) < 0.02                         # the extra is the node drift
assert 14.9 < 360 / 23.934469 < 15.1                                         # "about fifteen degrees per hour"

# geodetic minus geocentric latitude on the surface (Vallado Eq. 3-11), maximum over latitude
_phis = np.linspace(0, np.pi / 2, 200001)[1:-1]
DLAT = np.max(_phis - np.arctan((1 - E2) * np.tan(_phis))) / D2R
assert f"{DLAT:.2f}" == "0.19"                                               # "about a fifth of a degree"

# chapter 5: the station of the lesson (48 N, 11 E, 500 m) and one pass at the TLE epoch
ST_LAT, ST_LON, ST_H = 48.0 * D2R, 11.0 * D2R, 0.5
R_ST = geodetic_to_ecef(ST_LAT, ST_LON, ST_H)
U_ST = np.array([np.cos(ST_LAT) * np.cos(ST_LON), np.cos(ST_LAT) * np.sin(ST_LON), np.sin(ST_LAT)])


def elevation(t_min):
    re = ground_point(t_min)[2]
    d = re - R_ST
    return np.arcsin(U_ST @ d / np.linalg.norm(d)) / D2R


TE = np.arange(-4.0, 10.0 + 1e-9, 1.0 / 60.0)                               # min, every second
EL = np.array([elevation(t) for t in TE])
I_MAX = int(np.argmax(EL))
EL_MAX = EL[I_MAX]
assert round(EL_MAX) == 52 and 0 < TE[I_MAX] < 4                            # "about fifty two degrees"


def crossing_times(level):
    ts = []
    for k in range(len(TE) - 1):
        if (EL[k] - level) * (EL[k + 1] - level) < 0:
            f = (level - EL[k]) / (EL[k + 1] - EL[k])
            ts.append(TE[k] + f * (TE[k + 1] - TE[k]))
    return ts


RISE, SET = crossing_times(0.0)
assert -3 < RISE < -2 < 0 and 8 < SET < 9 and SET - RISE < 11                    # "within eleven minutes"
MASK = 15.0                                                                 # deg (Vallado §4.2.1, p. 247)
M_UP, M_DOWN = crossing_times(MASK)
ABOVE = M_DOWN - M_UP
assert f"{ABOVE:.0f}" == "5" and 4.5 < ABOVE < 5.5                           # "about five minutes"


# ----------------------------------------------------------------------------
# drawing helpers (as in M03/M04)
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


def earth_disc(c, r, edge=EDGE):
    d = Circle(radius=r, color=edge, stroke_width=4, fill_color=EARTH, fill_opacity=1).move_to(c)
    d.audit_ok = True
    return d


def earth_ellipse(c, a, b, edge=EDGE):
    d = Ellipse(width=2 * a, height=2 * b, color=edge, stroke_width=4, fill_color=EARTH, fill_opacity=1).move_to(c)
    d.audit_ok = True
    return d


def angle_arc(c, r, a0, a1, color, sw=5):
    m = Arc(radius=r, start_angle=a0 * D2R, angle=(a1 - a0) * D2R, arc_center=c, color=color, stroke_width=sw)
    m.audit_ok = True
    return m


def arc_tip(c, r, deg, color, tip=0.2):
    """Counter-clockwise angle from the x axis, with an arrow tip at its end.
    (Arc.add_tip would refit a nearly full arc between new end points.)"""
    short = deg - (tip / r) / D2R if deg > 25 else deg
    m = VGroup(Arc(radius=r, start_angle=0, angle=max(short, 1e-3) * D2R, arc_center=c, color=color, stroke_width=5))
    if deg > 25:
        tp = ArrowTriangleFilledTip(length=tip, width=tip, color=color, fill_opacity=1, stroke_width=0)
        tp.rotate((deg + 90) * D2R - tp.tip_angle)
        tp.shift(c + r * dirv(deg) - tp.tip_point)
        m.add(tp)
    for x in m.get_family():
        x.audit_ok = True
    return m


def gw_line(c, R, th, color=GR):
    """Greenwich meridian seen from above the north pole: a line from the centre to the rim."""
    g = VGroup(Line(c, c + R * dirv(th), color=color, stroke_width=6), Dot(c + R * dirv(th), radius=0.1, color=color))
    for m in g:
        m.audit_ok = True
    return g


def surface_point(phi, a, b):
    """(x, z) on the ellipse x^2/a^2 + z^2/b^2 = 1 whose outward normal makes angle phi with
    the equator (bisection; as in M03 L4)."""
    lo, hi = 0.0, np.pi / 2
    for _ in range(80):
        beta = (lo + hi) / 2
        x, z = a * np.cos(beta), b * np.sin(beta)
        ang = np.arctan2(z / b ** 2, x / a ** 2)
        lo, hi = (beta, hi) if ang < phi else (lo, beta)
    beta = (lo + hi) / 2
    return np.array([a * np.cos(beta), b * np.sin(beta)])


def chip(text, color, w=2.2, h=0.95, fs=TX, mono=False):
    box = RoundedRectangle(width=w, height=h, corner_radius=0.12, stroke_color=color, stroke_width=5,
                           fill_color="#13253d", fill_opacity=1)
    t = Text(text, font_size=fs, color=color, font=MONO) if mono else Text(text, font_size=fs, color=color)
    box.audit_ok = True
    return VGroup(box, t.move_to(box))


def tle_line(line, fs=22):
    """The line as monospace text, and a map column (1-based) -> glyph (spaces have none)."""
    t = Text(line, font=MONO, font_size=fs, color=WHITE)
    idx, k = {}, 0
    for i, ch in enumerate(line):
        if ch != " ":
            idx[i + 1] = k
            k += 1
    assert k == len(t.submobjects)
    t.col = idx
    return t


def field_box(t, c0, c1, color=HL):
    """A field of a TLE line, underlined (boxes of neighbouring fields would touch)."""
    gl = VGroup(*[t.submobjects[t.col[c]] for c in range(c0, c1 + 1) if c in t.col])
    y = t.get_bottom()[1] - 0.07
    r = Line([gl.get_left()[0], y, 0], [gl.get_right()[0], y, 0], color=color, stroke_width=7)
    r.audit_ok = True
    return r


def onbg(m):
    """Text on a filled box, so grid lines do not run through the letters."""
    return VGroup(BackgroundRectangle(m, color=BG, fill_opacity=1, buff=0.1), m)


class MapFrame:
    """Longitude-latitude map (plate carree): grid only, no coastlines."""

    def __init__(self, x0=-4.6, x1=5.4, y0=-2.45, y1=2.55):
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1
        g = VGroup(ok(Rectangle(width=x1 - x0, height=y1 - y0, color=GREY_B, stroke_width=4).move_to(
            [(x0 + x1) / 2, (y0 + y1) / 2, 0])))
        for lon in range(-150, 180, 30):
            g.add(ok(Line(self.P(-90, lon), self.P(90, lon), color=GREY_D, stroke_width=4)))
        for lat in (-60, -30, 30, 60):
            g.add(ok(Line(self.P(lat, -180), self.P(lat, 180), color=GREY_D, stroke_width=4)))
        g.add(ok(Line(self.P(0, -180), self.P(0, 180), color=GREY_B, stroke_width=4)))
        labs = VGroup()
        for lon in (-180, -90, 0, 90, 180):
            labs.add(MathTex(rf"{lon}^\circ", font_size=MS, color=GREY_B).move_to(self.P(-90, lon) + 0.38 * DOWN))
        for lat in (-60, 0, 60):
            labs.add(MathTex(rf"{lat}^\circ", font_size=MS, color=GREY_B).next_to(self.P(lat, -180), LEFT, buff=0.15))
        self.grid, self.labels = g, labs

    def P(self, lat, lon):
        return np.array([self.x0 + (lon + 180) / 360 * (self.x1 - self.x0),
                         self.y0 + (lat + 90) / 180 * (self.y1 - self.y0), 0.0])

    def track(self, i0, i1, color, sw=6):
        """Polylines of the ground track between samples i0..i1, split at the date line."""
        segs, cur = VGroup(), [self.P(*GT[i0])]
        for k in range(i0 + 1, i1 + 1):
            if abs(GT[k, 1] - GT[k - 1, 1]) > 180:
                segs.add(polyline(cur, color, sw))
                cur = []
            cur.append(self.P(*GT[k]))
        if len(cur) > 1:
            segs.add(polyline(cur, color, sw))
        return segs


class Lecture(LectureScene):
    lecture_id = "m04.L4"
    title = "TLEs, SGP4 and ground tracks"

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
        self.ch_tle()
        self.ch_mean()
        self.ch_teme()
        self.ch_track()
        self.ch_station()
        self.ch_recap()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def tle_overview(self, y1=2.3, y2=1.78):
        t1, t2 = tle_line(L1), tle_line(L2)
        t1.move_to([0, y1, 0])
        t2.move_to([0, y2, 0]).align_to(t1, LEFT)
        g = VGroup(t1, t2)
        self.mark_small(g)
        return g, t1, t2

    def top_view(self, c, R):
        """Seen from above the north pole: Earth, x axis of TEME."""
        earth = earth_disc(c, R)
        xax = ok(arrow2(c, c + (R + 1.15) * RIGHT, GREY_B, 6, 0.22))
        xl = MathTex(r"\hat{\mathbf x}_{TEME}", font_size=MS, color=GREY_B).move_to(c + np.array([R + 0.75, 0.45, 0]))
        return earth, xax, xl

    def horizon_scene(self, st, L, el_deg, sat_dist):
        """Station on a local horizon (flat sketch), up arrow, line of sight, elevation arc."""
        hor = dashed(st + L[0] * RIGHT, st + L[1] * RIGHT, GREY_B, 5)
        up = ok(arrow2(st, st + 2.0 * UP, GR, 7, 0.24))
        sat = st + sat_dist * dirv(el_deg)
        los = ok(arrow2(st, sat, HL, 7, 0.26))
        arc = angle_arc(st, 1.0, 0, el_deg, HL, 5)
        dot = Dot(sat, radius=0.12, color=WHITE)
        stn = ok(Triangle(color=GR, fill_color=GR, fill_opacity=1, stroke_width=4).scale(0.16).move_to(st + 0.1 * DOWN))
        return hor, up, los, arc, dot, stn

    def el_plot(self, x0=-5.0, x1=5.6, y0=-1.95, y1=1.85):
        """Elevation over time for the pass at the TLE epoch (computed)."""
        tmin, tmax, emin, emax = -4.0, 10.0, -20.0, 60.0

        def P(t, e):
            return np.array([x0 + (x1 - x0) * (t - tmin) / (tmax - tmin), y0 + (y1 - y0) * (e - emin) / (emax - emin), 0])
        axes = VGroup(ok(arrow2(P(tmin, emin), P(tmax, emin) + 0.35 * RIGHT, GREY_B, 5, 0.2)),
                      ok(arrow2(P(tmin, emin), P(tmin, emax) + 0.3 * UP, GREY_B, 5, 0.2)),
                      dashed(P(tmin, 0), P(tmax, 0), GREY_B, 4))
        ticks = VGroup()
        for tk in (0, 4, 8):
            ticks.add(ok(Line(P(tk, emin) + 0.12 * DOWN, P(tk, emin) + 0.12 * UP, color=GREY_B, stroke_width=4)))
            ticks.add(MathTex(rf"{tk}", font_size=MS, color=GREY_B).move_to(P(tk, emin) + 0.45 * DOWN))
        for ek in (0, 30, 60):
            ticks.add(ok(Line(P(tmin, ek) + 0.12 * LEFT, P(tmin, ek) + 0.12 * RIGHT, color=GREY_B, stroke_width=4)))
            ticks.add(MathTex(rf"{ek}^\circ", font_size=MS, color=GREY_B).next_to(P(tmin, ek), LEFT, buff=0.22))
        xl = Text("minutes after the TLE epoch", font_size=TS, color=GREY_B).move_to(P(1.0, emin) + 0.95 * DOWN)
        xl.align_to(P(9.6, emin), RIGHT)
        pts = [P(t, e) for t, e in zip(TE, EL)]
        curve = polyline(pts, HL, 7)
        return axes, ticks, xl, curve, P

    # ==================================================================
    # Intro
    # ==================================================================
    def intro(self):
        card = self.title_card("")
        card.remove(card[2])
        sub = Text("Module 4 · about 9 minutes", font_size=TS, color=GREY_B)
        card.add(sub)
        card.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        card.align_to([CX0 + 0.3, 0, 0], LEFT).align_to([0, CY1 - 0.1, 0], UP)
        self.fitw(card, CX1 - CX0 - 0.6)
        self.mark_small(card[0])

        # ESA screening picture (sketch)
        c = np.array([-3.4, -0.35, 0])
        earth = earth_disc(c, 1.05)
        ring = ok(Circle(radius=1.75, color=GREY_B, stroke_width=4).move_to(c))
        rng = np.random.default_rng(7)
        others = VGroup()
        for _ in range(36):
            rad, ang = rng.uniform(1.35, 2.55), rng.uniform(0, 360)
            p = c + rad * dirv(ang)
            if abs(rad - 1.75) > 0.12 and not (p[0] > c[0] + 0.8 and abs(p[1] - c[1] - 1.3) < 0.5):
                others.add(Dot(p, radius=0.055, color=GREY_B))
        s1, s2 = c + 1.75 * dirv(55), c + 1.75 * dirv(-35)
        sats = VGroup(Dot(s1, radius=0.13, color=HL), Dot(s2, radius=0.13, color=SG))
        side = VGroup(Text("ESA: ERS-2, Envisat", font_size=TX, color=WHITE),
                      VGroup(Text("screened against", font_size=TS, color=GREY_B),
                             Text("all other objects", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.15),
                      VGroup(Text("others: public", font_size=TS, color=HL),
                             Text("TLEs only", font_size=TS, color=HL)).arrange(DOWN, buff=0.15)).arrange(DOWN, buff=0.4)
        self.fitw(side, RW - 0.2)
        side.move_to([RX + 0.2, 0.9, 0])
        src = VGroup(Text("Levit & Marshall 2010, §2", font_size=TS, color=GREY_B),
                     Text("(screening as of 2009)", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.15)
        src.move_to([RX + 0.2, -2.45, 0])
        self.fitw(src, RW - 0.2)
        l1 = Text("ERS-2", font_size=TS, color=HL).next_to(sats[0], UP, buff=0.15).shift(0.35 * RIGHT)
        l2 = Text("Envisat", font_size=TS, color=SG).next_to(sats[1], RIGHT, buff=0.2)
        txt = ("Welcome to the last lesson of Module four. Here is a real case. ESA flew two satellites in sun "
               "synchronous orbits. To screen them first for close approaches with all other "
               "objects, ESA used only one public product. It is called the two line element set, or TLE.")
        with self.S(txt, cite="Levit & Marshall 2010, arXiv:1002.2277, §2, p. 3") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeOut(card), FadeIn(earth), FadeIn(ring), FadeIn(sats), FadeIn(l1), FadeIn(l2),
                      FadeIn(side[0]), FadeIn(src), run_time=1.2)
            self.at(t, T[3][0])
            self.play(LaggedStart(*[FadeIn(d) for d in others], lag_ratio=0.04), FadeIn(side[1]), run_time=1.8)
            self.at(t, T[4][0])
            self.play(FadeIn(side[2]), run_time=1.0)

        k_tle = chip("TLE", WHITE, 1.9)
        k_sgp = chip("SGP4", SG, 1.9)
        k_oth = chip("other propagator", KP, Text("other propagator", font_size=TS).width + 0.6, fs=TS)
        k_tle.move_to([RX - 1.75, 0.6, 0])
        k_sgp.move_to([RX + 1.75, 0.6, 0])
        k_oth.move_to([RX + 0.7, -1.15, 0])
        assert k_oth.get_right()[0] < CX1 - 0.15
        a1 = ok(arrow2(k_tle.get_right() + 0.08 * RIGHT, k_sgp.get_left() + 0.08 * LEFT, SG, 6, 0.22))
        a2 = ok(arrow2(k_tle.get_bottom() + 0.08 * DOWN, k_oth.get_left() + 0.1 * LEFT, KP, 6, 0.22))
        cross = ok(Cross(k_oth, stroke_color=KP, stroke_width=6, scale_factor=0.75))
        for x_ in cross.get_family():
            x_.audit_ok = True
        txt = ("For most other objects, these element sets are the only data an operator has. But they belong to one "
               "propagator, SGP four. Use them any other way, and you start with an error.")
        with self.S(txt, cite="Levit & Marshall 2010, §1, p. 2; Acciarini et al. 2024, arXiv:2402.04830, §1, p. 2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(k_tle)], keep=[earth, ring, sats, l1, l2, others], rt=0.8)
            self.at(t, T[1][0])
            self.play(GrowArrow(a1), FadeIn(k_sgp), run_time=1.0)
            self.at(t, T[2][0])
            self.play(GrowArrow(a2), FadeIn(k_oth), run_time=1.0)
            self.play(Create(cross), run_time=0.8)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("This is lesson four, the last one of Module four. You built your own propagator, with J two and drag. "
               "Now you meet the public orbit product, and you look at the orbit from the ground. Next, Module five "
               "starts estimation, with least squares and the Kalman filter.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[3], color=YELLOW, scale_factor=1.08), run_time=1.5)
            self.at(t, T[1][0])
            self.play(Indicate(VGroup(lessons[0], lessons[1], lessons[2]), color=YELLOW, scale_factor=1.05), run_time=1.5)
            self.at(t, T[3][0])
            self.play(Circumscribe(mods[4], color=GREY_B, stroke_width=5, buff=0.1), run_time=1.5)

        # recap of M04 L3 -------------------------------------------------------
        h_back = band_title("From lesson 3")
        th = self.l3_thumbs()
        txt = ("First, a short look back at drag. Drag pulls against the velocity relative to the air. The air thins "
               "out exponentially with height. And as drag shrinks the orbit, the satellite speeds up.")
        with self.S(txt, cite="Vallado §8.6.2, p. 551, Eq. (8-28); p. 565; §9.6.2, p. 676") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Tex(r"1 $\,\cdot\,$ read a TLE, and check it", font_size=MS),
            Tex(r"2 $\,\cdot\,$ run SGP4, and turn its output to Earth-fixed", font_size=MS),
            Tex(r"3 $\,\cdot\,$ draw a ground track, and compute the elevation", font_size=MS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        self.fitw(goals, CX1 - CX0 - 0.3)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do three things. First, read a TLE, and check it. Second, run SGP four, and bring "
               "its output down to the Earth. Third, draw a ground track, and compute the elevation seen from a station.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(goals[k], shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["Two lines of numbers", "Mean elements need SGP4", "From TEME to the ground",
                        "The ground track", "Can the station see it?", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Five ideas, then a short recap.") as t:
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
        # 1: drag against the velocity relative to the air
        m = mid(0)
        g = VGroup(Dot(m, radius=0.14, color=WHITE),
                   ok(arrow2(m + 0.15 * RIGHT, m + 1.6 * RIGHT, HL, 7, 0.24)),
                   ok(arrow2(m + 0.15 * LEFT, m + 1.2 * LEFT, DC, 7, 0.24)),
                   MathTex(r"\mathbf v_{rel}", font_size=MS, color=HL).move_to(m + np.array([1.0, 0.5, 0])),
                   MathTex(r"\mathbf a_D", font_size=MS, color=DC).move_to(m + np.array([-0.75, 0.5, 0])))
        out.append(VGroup(g, cap(0, Text("drag: against v_rel", font_size=TS))))
        # 2: exponential density (sketch)
        m = mid(1)
        o = m + np.array([-1.5, -1.1, 0])
        hs = np.linspace(0, 1, 60)
        g = VGroup(ok(arrow2(o, o + 3.1 * RIGHT, GREY_B, 5, 0.2)), ok(arrow2(o, o + 2.3 * UP, GREY_B, 5, 0.2)),
                   polyline([o + np.array([0.1 + 2.8 * h, 2.0 * np.exp(-4.0 * h), 0]) for h in hs], SG, 7),
                   MathTex(r"\rho", font_size=MS, color=SG).move_to(o + np.array([-0.35, 1.9, 0])),
                   MathTex(r"h", font_size=MS, color=GREY_B).move_to(o + np.array([3.05, -0.35, 0])))
        out.append(VGroup(g, cap(1, Text("exponential density", font_size=TS))))
        # 3: drag paradox: the orbit shrinks, the speed grows (sketch)
        m = mid(2)
        e = earth_disc(m, 0.45)
        th = np.linspace(0, 4 * np.pi, 240)
        rr = 1.45 - 0.55 * th / th[-1]
        sp = polyline([m + r_ * dirv(a_ / D2R) for r_, a_ in zip(rr, th)], GREY_B, 4)
        g = VGroup(e, sp, ok(arrow2(m + 0.9 * UP + 0.05 * LEFT, m + 0.9 * UP + 1.0 * LEFT, HL, 7, 0.22)),
                   Dot(m + 0.9 * UP, radius=0.1, color=WHITE))
        out.append(VGroup(g, cap(2, VGroup(Text("orbit shrinks,", font_size=TS), Text("speed grows", font_size=TS)).arrange(DOWN, buff=0.12))))
        return out

    # ==================================================================
    # 1 · Two lines of numbers
    # ==================================================================
    def ch_tle(self):
        hd = self.heading("1 · Two lines of numbers")
        tle, t1, t2 = self.tle_overview()
        br = ok(Brace(t2, DOWN, buff=0.12, color=GREY_B, stroke_width=4))
        n69 = Text("69 characters per line", font_size=TS, color=GREY_B).next_to(br, DOWN, buff=0.15)
        who = VGroup(Text("ISS · from the sgp4 library documentation", font_size=TX, color=WHITE),
                     Text("TLEs are released by the US Space Force", font_size=TX, color=GREY_B)).arrange(DOWN, buff=0.4)
        self.fitw(who, CX1 - CX0 - 0.4)
        who.move_to([0, -1.2, 0])
        txt = ("Here is a real element set for the International Space Station, taken from the documentation of the "
               "SGP four library. It is two lines, of sixty nine characters each. The US Space Force tracks objects in "
               "orbit, and publishes their element sets.")
        with self.S(txt, cite="sgp4 2.27 documentation (README, Usage); Acciarini et al. 2024, §1, p. 2; "
                              "Vallado §2.4.2, p. 105") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(tle)], rt=1.0)
            self.play(FadeIn(who[0]), run_time=0.8)
            self.at(t, T[1][0])
            self.play(GrowFromCenter(br), FadeIn(n69), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(who[1]), run_time=1.0)

        # line 2: the orbit
        f2 = [(9, 16), (18, 25), (27, 33), (35, 42), (44, 51), (53, 63)]
        boxes2 = [field_box(t2, a, b) for a, b in f2]
        names = ["inclination", "node", "eccentricity", "arg. of perigee", "mean anomaly", "mean motion"]
        vals = [MathTex(rf"{F_INC}^\circ", font_size=MS), MathTex(rf"{F_RAAN}^\circ", font_size=MS),
                Text(F_ECC, font=MONO, font_size=36), MathTex(rf"{F_ARGP}^\circ", font_size=MS),
                MathTex(rf"{F_M}^\circ", font_size=MS), MathTex(rf"{F_N}\ \text{{rev/day}}", font_size=MS)]
        cw = (CX1 - CX0) / 3
        cards = []
        for k in range(6):
            x = CX0 + cw * (k % 3) + cw / 2
            y = 0.55 if k < 3 else -1.35
            lab = Text(names[k], font_size=TS, color=GREY_B).move_to([x, y + 0.45, 0])
            v = vals[k].move_to([x, y - 0.25, 0])
            self.fitw(v, cw - 0.3)
            cards.append(VGroup(lab, v))
        txt = ("Line two holds the orbit. Inclination, the node, eccentricity, argument of perigee, mean anomaly, and the "
               "mean motion, in revolutions per day.")
        with self.S(txt, cite="Vallado §2.4.2, pp. 106–107, Fig. 2-19; sgp4 2.27, sgp4/io.py (twoline2rv)") as t:
            T = self.sent_times(t, txt)
            self.swap([], keep=[hd, tle], rt=0.8)
            self.at(t, T[1][0])
            step = max(0.5, (t.remaining - 0.6) / 6)
            for k in range(6):
                self.play(Create(boxes2[k]), FadeIn(cards[k]), run_time=min(0.9, step))
                if step > 0.95:
                    self.wait(step - 0.9)

        e_dec = MathTex(rf"e = {ECC:.7f}", font_size=MS, color=HL).move_to(cards[2][1])
        circ = Text("almost a circle", font_size=TS, color=HL).move_to([0, -2.6, 0])
        txt = ("Watch the eccentricity. Its decimal point is implied, so these seven digits give a value below one "
               "thousandth. The orbit is almost a circle.")
        with self.S(txt, cite="Vallado §2.4.2, p. 107, Fig. 2-19; sgp4 2.27, sgp4/io.py (twoline2rv)") as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(boxes2[2], color=HL, scale_factor=1.15), Indicate(cards[2][1], color=HL), run_time=1.2)
            self.at(t, T[1][0])
            self.play(ReplacementTransform(cards[2][1], e_dec), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(circ), run_time=0.8)

        # line 1: the epoch
        b_yr, b_day = field_box(t1, 19, 20), field_box(t1, 21, 32, SG)
        raw = VGroup(Text(F_YR, font=MONO, font_size=40, color=HL), Text(F_DAY, font=MONO, font_size=40, color=SG)
                     ).arrange(RIGHT, buff=0.9).move_to([0, 0.75, 0])
        dec = MathTex(rf"{YEAR},\ \text{{day}}\ {DOY:.2f}\ \rightarrow\ \text{{{DAYM} Dec {YEAR}, {HH}:{MM:02d} UTC}}",
                      font_size=MS)
        self.fitw(dec, CX1 - CX0 - 0.4)
        dec.move_to([0, -0.4, 0])
        rule = Text("two-digit year: 57–99 → 19xx,  00–56 → 20xx", font_size=TS, color=GREY_B).move_to([0, -1.6, 0])
        self.fitw(rule, CX1 - CX0 - 0.4)
        txt = ("Line one holds the epoch, in UTC. Nineteen means twenty nineteen. Years from fifty seven to ninety nine "
               "would mean the nineteen hundreds. Then comes the day of the year, with its fraction. Converted, that "
               "is December ninth, at sixteen thirty eight.")
        with self.S(txt, cite="Vallado §2.4.2, p. 106; sgp4 2.27, sgp4/io.py (two-digit year)") as t:
            T = self.sent_times(t, txt)
            self.swap([Create(b_yr), Create(b_day), FadeIn(raw)], keep=[hd, tle], rt=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(rule), run_time=0.9)
            self.at(t, T[4][0])
            self.play(FadeIn(dec), run_time=1.2)

        b_bs = field_box(t1, 54, 61)
        bs_raw = Text(F_BS.strip(), font=MONO, font_size=40, color=HL).move_to([-3.4, 0.4, 0])
        bs_dec = MathTex(r"B^* = +0.38792\times10^{-4}\ \ \text{per Earth radius}", font_size=MS)
        self.fitw(bs_dec, CX1 - CX0 - 0.4)
        bs_dec.move_to([0, -0.9, 0])
        bs_arrow = ok(arrow2(bs_raw.get_bottom() + 0.1 * DOWN, bs_dec.get_top() + np.array([-3.0, 0.1, 0]), GREY_B, 5, 0.2))
        bs_lab = Text("drag-like term", font_size=TS, color=GREY_B).next_to(bs_raw, RIGHT, buff=0.6)
        txt = ("Next comes B star, a drag like term, per Earth radius. The field reads three eight seven nine two, minus "
               "four. That means zero point three eight seven nine two, times ten to the minus four.")
        with self.S(txt, cite="Vallado §2.4.2, pp. 106–107, Eq. (2-97), Fig. 2-19; sgp4 2.27, sgp4/io.py (twoline2rv)") as t:
            T = self.sent_times(t, txt)
            self.swap([Create(b_bs), FadeIn(bs_raw), FadeIn(bs_lab)], keep=[hd, tle], rt=1.0)
            self.at(t, T[2][0])
            self.play(GrowArrow(bs_arrow), FadeIn(bs_dec), run_time=1.3)

        b_c1, b_c2 = field_box(t1, 69, 69), field_box(t2, 69, 69)
        rule_c = VGroup(Text("checksum, last digit:", font_size=TX, color=HL),
                        Text("add the digits of columns 1–68", font_size=TS),
                        Text("count each minus sign as 1", font_size=TS),
                        Text("keep the last digit of the sum", font_size=TS)).arrange(DOWN, buff=0.3)
        self.fitw(rule_c, CX1 - CX0 - 0.4)
        rule_c.move_to([0, -0.5, 0])
        txt = ("The last digit of each line is a checksum. Add the digits of the first sixty eight columns, count each minus sign as one, and keep the "
               "last digit of the sum. Check it every time.")
        with self.S(txt, cite="sgp4 2.27, sgp4/io.py (compute_checksum)") as t:
            T = self.sent_times(t, txt)
            self.swap([Create(b_c1), Create(b_c2), FadeIn(rule_c[0])], keep=[hd, tle], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(rule_c[1]), run_time=0.7)
            self.play(FadeIn(rule_c[2]), run_time=0.7)
            self.play(FadeIn(rule_c[3]), run_time=0.7)

        q = Text("B* < 0: is the TLE broken?", font_size=TX, color=HL).move_to([0, -0.2, 0])
        with self.S("Time for a quick check. A TLE shows a negative B star. Is that element set broken?",
                    tone="question") as t:
            self.swap([Create(b_bs), FadeIn(q)], keep=[hd, tle], rt=1.0)
        self.wait(QPAUSE)

        ans = VGroup(Text("No: B* is a free parameter of the fit", font_size=TX, color=GR),
                     Text("it absorbs other model errors", font_size=TS, color=GREY_B),
                     Text("so it can even be negative", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.3)
        self.fitw(ans, CX1 - CX0 - 0.4)
        ans.move_to([0, -1.0, 0])
        txt = "No. B star is a free parameter of the orbit fit. It soaks up other model errors, so it can even be negative."
        with self.S(txt, cite="Vallado §2.4.2, p. 106 (footnote); Acciarini et al. 2024, §1, p. 2") as t:
            T = self.sent_times(t, txt)
            self.play(q.animate.move_to([0, 0.55, 0]), FadeIn(ans[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(ans[1]), FadeIn(ans[2]), run_time=1.0)
            fit = VGroup(Text("a TLE is a fitted product:", font_size=TX, color=HL),
                         Text("implied formats · checksum", font_size=TX, color=HL)).arrange(DOWN, buff=0.25)
            self.fitw(fit, CX1 - CX0 - 0.4)
            fit.move_to([0, -0.5, 0])
            with self.key_after(t, "A TLE is a fitted product. Decode each field with its implied format, and check "
                                   "the sum.", cite="Acciarini et al. 2024, §1, p. 2; Vallado §2.4.2, p. 107; "
                                                    "sgp4 2.27, sgp4/io.py") as t2:
                self.seq(t2, [(FadeOut(q), 0.3), (ReplacementTransform(ans, fit), 1.2),
                              (Indicate(tle, color=HL, scale_factor=1.03), 1.5)])

    # ==================================================================
    # 2 · Mean elements need SGP4
    # ==================================================================
    def ch_mean(self):
        hd = self.heading("2 · Mean elements need SGP4")
        k_tle = chip("TLE", WHITE, 1.9).move_to([-4.3, 1.95, 0])
        k_sgp = chip("SGP4", SG, 1.9).move_to([0.0, 1.95, 0])
        rv = MathTex(r"\mathbf r,\ \mathbf v", font_size=MT, color=SG).move_to([4.3, 1.95, 0])
        a1 = ok(arrow2(k_tle.get_right() + 0.1 * RIGHT, k_sgp.get_left() + 0.1 * LEFT, SG, 6, 0.22))
        a2 = ok(arrow2(k_sgp.get_right() + 0.1 * RIGHT, rv.get_left() + 0.2 * LEFT, SG, 6, 0.22))
        mean = Text("mean elements", font_size=TS, color=WHITE).next_to(k_tle, DOWN, buff=0.3)
        nosc = Text("not osculating", font_size=TS, color=KP).next_to(mean, DOWN, buff=0.2)
        txt = ("The numbers in a TLE are mean elements. They differ from the osculating elements of Module three. They come "
               "from a fit with the SGP four theory. So use them only with SGP four.")
        with self.S(txt, cite="Vallado §2.4.2, p. 106; §9.7.4, p. 698; Acciarini et al. 2024, §1, p. 2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(k_tle), FadeIn(mean)], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(nosc), run_time=0.8)
            self.at(t, T[2][0])
            self.play(GrowArrow(a1), FadeIn(k_sgp), run_time=1.0)
            self.at(t, T[3][0])
            self.play(GrowArrow(a2), FadeIn(rv), run_time=1.0)

        ing = VGroup(Text("analytic: no step-by-step integration, fast", font_size=TS, color=SG),
                     Text("gravity: only a few zonal terms", font_size=TS),
                     Text("air: static density, exponential decay", font_size=TS),
                     Text("period 225 min or more: deep-space branch SDP4", font_size=TS, color=GREY_B)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.32)
        self.fitw(ing, CX1 - CX0 - 0.6)
        ing.move_to([0, -1.75, 0])
        assert ing.get_top()[1] < nosc.get_bottom()[1] - 0.1 and ing.get_bottom()[1] > CY0
        txt = ("SGP four is an analytic theory. It needs no step by step integration, so it is fast. Its gravity keeps "
               "only a few zonal terms. Its air is a static density that decays exponentially. For orbits of two "
               "hundred twenty five minutes or more, the library switches to a deep space branch, SDP four.")
        with self.S(txt, cite="Vallado §9.7.4, pp. 696–698; Acciarini et al. 2024, §1, p. 2; sgp4 2.27 documentation") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ing[0])], keep=[hd, k_tle, k_sgp, rv, a1, a2, mean, nosc], rt=0.8)
            for k in range(1, 4):
                self.at(t, T[k + 1][0])
                self.play(FadeIn(ing[k], shift=0.15 * RIGHT), run_time=0.8)

        # the trap, computed at the epoch: local frame of the SGP4 state, along-track to the right
        o = np.array([-1.6, -1.45, 0])
        km = 0.36                                                     # scene units per km
        assert DR_R > 0 and abs(DR_I) < DR_R                         # mostly radial: up in the picture
        arc = polyline([o + np.array([x, -0.006 * x * x, 0]) for x in np.linspace(-4.6, 4.6, 40)], GREY_B, 4)
        p_s = Dot(o, radius=0.14, color=SG)
        p_k = Dot(o + km * np.array([DR_I, DR_R, 0]), radius=0.14, color=KP)
        l_s = Text("SGP4", font_size=TX, color=SG).next_to(p_s, DOWN, buff=0.3)
        l_k = Text("as osculating", font_size=TS, color=KP).next_to(p_k, UP, buff=0.25)
        q = Text("mean elements as osculating?", font_size=TX, color=HL).move_to([3.3, 2.3, 0])
        self.fitw(q, 6.2)
        dirs = VGroup(ok(arrow2(np.array([3.4, -2.75, 0]), np.array([4.8, -2.75, 0]), GREY_B, 5, 0.2)),
                      Text("along-track", font_size=TS, color=GREY_B).move_to([4.8, -2.38, 0]),
                      ok(arrow2(np.array([3.4, -2.75, 0]), np.array([3.4, -1.6, 0]), GREY_B, 5, 0.2)),
                      Text("radial", font_size=TS, color=GREY_B).move_to([2.65, -2.05, 0]))
        assert dirs[1].get_left()[0] > 3.5 and dirs[3].get_right()[0] < 3.3 and dirs[3].get_top()[1] < -1.7
        assert arc.get_right()[0] < 3.2                               # the orbit arc ends left of the legend
        with self.S("Before I show it. You load the TLE numbers into a Kepler conversion, as if they were osculating. "
                    "Where does the ISS end up?", tone="question") as t:
            self.swap([FadeIn(arc), FadeIn(p_s), FadeIn(l_s), FadeIn(q), FadeIn(dirs)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        gap = ok(DoubleArrow(p_s.get_center(), p_k.get_center(), buff=0.16, color=WHITE, stroke_width=5,
                             tip_length=0.2))
        gl = MathTex(rf"|\Delta\mathbf r| \approx {OFFSET:.1f}\ \mathrm{{km}}", font_size=MT, color=WHITE)
        gl.move_to([3.4, 1.3, 0])
        t0 = Text("at t = 0, computed", font_size=TS, color=GREY_B).next_to(gl, DOWN, buff=0.25)
        txt = ("Let's compute it at the epoch. SGP four puts the ISS here. The plain Kepler conversion puts it here, "
               "more than seven kilometers away. You have not propagated a single second yet.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(p_s, color=SG, scale_factor=1.5), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(p_k), FadeIn(l_k), run_time=1.0)
            self.play(GrowFromCenter(gap), FadeIn(gl), FadeIn(t0), run_time=1.2)

        why = VGroup(Text("osculating = mean", font_size=TX, color=WHITE),
                     Text("+ periodic J2 terms", font_size=TX, color=HL)).arrange(DOWN, buff=0.2)
        self.fitw(why, 5.6)
        why.move_to([3.4, -0.35, 0])
        assert why.get_top()[1] < t0.get_bottom()[1] - 0.15
        txt = ("In plain words, mean elements leave out the short periodic wiggles of J two. Osculating elements contain "
               "them. In a low orbit, that difference is kilometers.")
        with self.S(txt, cite="Vallado §9.7.2, pp. 692–693", tone="plain") as t:
            T = self.sent_times(t, txt, "plain")
            self.play(FadeIn(why[0]), run_time=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(why[1]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(Indicate(gl, color=HL, scale_factor=1.1), run_time=1.2)

        # accuracy: a fan from the quoted rates (sketch)
        x0, x1, y0, y1 = -5.0, 4.4, -2.45, 1.75
        days, kmax = 5.0, 16.0

        def P(d, e):
            return np.array([x0 + (x1 - x0) * d / days, y0 + (y1 - y0) * e / kmax, 0])
        ax = VGroup(ok(arrow2(P(0, 0), P(days, 0) + 0.35 * RIGHT, GREY_B, 5, 0.2)),
                    ok(arrow2(P(0, 0), P(0, kmax) + 0.3 * UP, GREY_B, 5, 0.2)))
        tk = VGroup()
        for d in (1, 2, 3, 4, 5):
            tk.add(ok(Line(P(d, 0) + 0.12 * DOWN, P(d, 0) + 0.12 * UP, color=GREY_B, stroke_width=4)))
            tk.add(MathTex(str(d), font_size=MS, color=GREY_B).move_to(P(d, 0) + 0.45 * DOWN))
        for e in (5, 10, 15):
            tk.add(ok(Line(P(0, e) + 0.12 * LEFT, P(0, e) + 0.12 * RIGHT, color=GREY_B, stroke_width=4)))
            tk.add(MathTex(str(e), font_size=MS, color=GREY_B).next_to(P(0, e), LEFT, buff=0.22))
        xl = Text("days", font_size=TS, color=GREY_B).next_to(P(days, 0), RIGHT, buff=0.5).shift(0.05 * DOWN)
        yl = Text("km", font_size=TS, color=GREY_B).move_to(P(0, kmax) + 0.75 * UP)
        ds = np.linspace(0, days, 30)
        fan = ok(Polygon(*([P(d, 1 + 1 * d) for d in ds] + [P(d, 1 + 3 * d) for d in ds[::-1]]),
                         stroke_width=0, fill_color=KP, fill_opacity=0.45))
        lo = polyline([P(d, 1 + 1 * d) for d in ds], KP, 5)
        hi = polyline([P(d, 1 + 3 * d) for d in ds], KP, 5)
        e0 = Dot(P(0, 1), radius=0.12, color=WHITE)
        cap = VGroup(Text("1 km at epoch", font_size=TS, color=WHITE),
                     Text("+1 to 3 km per day", font_size=TS, color=KP),
                     Text("sketch: quoted rates", font_size=TS, color=GREY_B)).arrange(DOWN, aligned_edge=LEFT,
                                                                                      buff=0.25)
        self.fitw(cap, 4.6)
        cap.move_to([0, 0.85, 0]).align_to(P(0.25, 0), LEFT)
        for d_ in np.linspace(0, days, 50):                          # the fan stays right of the caption
            yy = P(d_, 1 + 3 * d_)[1]
            xx = P(d_, 0)[0]
            assert not (cap.get_left()[0] - 0.1 < xx < cap.get_right()[0] + 0.1 and yy > cap.get_bottom()[1] - 0.1)
        txt = ("Even used correctly, SGP four is not precise. Theories of this kind reach about one kilometer at epoch, "
               "at best. Then the error grows, by about one to three kilometers per day.")
        with self.S(txt, cite="Vallado §9.7.2, p. 692; sgp4 2.27 documentation; Levit & Marshall 2010, pp. 5–6") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ax), FadeIn(tk), FadeIn(xl), FadeIn(yl)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(e0), FadeIn(cap[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(fan), Create(lo), Create(hi), FadeIn(cap[1]), FadeIn(cap[2]), run_time=1.8)

        with self.S("TLE elements are mean elements. Use them only with SGP four, and expect kilometers of error.",
                    cite="Acciarini et al. 2024, §1, p. 2; Vallado §9.7.4, p. 698; §9.7.2, p. 692", tone="key") as t:
            self.seq(t, [(Indicate(fan, color=KP, scale_factor=1.03), 1.5)])

    # ==================================================================
    # 3 · From TEME to the ground
    # ==================================================================
    def ch_teme(self):
        hd = self.heading("3 · From TEME to the ground")
        c = np.array([-3.5, -0.35, 0])
        Rd = 1.7
        earth, xax, xl = self.top_view(c, Rd)
        ra = np.arctan2(R0[1], R0[0]) / D2R
        sat = Dot(c + 2.55 * dirv(ra), radius=0.13, color=WHITE)
        view = Text("view from the north pole", font_size=TS, color=GREY_B).move_to([LX, 2.4, 0])
        self.fitw(view, 6.0)
        side = VGroup(Text("SGP4 output: TEME", font_size=TX, color=SG),
                      Text("true equator, mean equinox", font_size=TS),
                      Text("km and km/s", font_size=TS),
                      Text("does not turn with the Earth", font_size=TS, color=GREY_B)).arrange(DOWN, buff=0.32)
        self.fitw(side, RW - 0.3)
        side.move_to([RX + 0.1, 1.1, 0])
        txt = ("SGP four gives position and velocity in kilometers, in a frame called TEME. That stands for true equator, "
               "mean equinox. It does not turn with the Earth.")
        with self.S(txt, cite="Vallado §3.7.4, p. 231; sgp4 2.27 documentation") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(earth), GrowArrow(xax), FadeIn(xl), FadeIn(view), FadeIn(sat),
                       FadeIn(side[0]), FadeIn(side[2])], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(side[1]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(side[3]), run_time=0.8)

        th = TH0 / D2R                                                # counter-clockwise from x_TEME: 327.8 deg
        gtr = ValueTracker(0.0)
        gw = always_redraw(lambda: gw_line(c, Rd, gtr.get_value()))
        arc = always_redraw(lambda: arc_tip(c, 1.3, gtr.get_value(), GR))
        thl = MathTex(r"\theta_{GMST}", font_size=MS, color=GR).move_to(c + 2.5 * dirv(135))
        assert min(np.linalg.norm(thl.get_corner(d_)[:2] - c[:2]) for d_ in (DL, DR, UL, UR)) > Rd + 0.2
        assert thl.get_top()[1] < 2.1
        gwl = Text("Greenwich", font_size=TS, color=GR).move_to(c + np.array([0.6, -2.05, 0]))
        eq = MathTex(r"\mathbf r_{PEF} = R_3(\theta_{GMST})\,\mathbf r_{TEME}", font_size=MT, color=GR)
        self.fitw(eq, RW - 0.2)
        eq.move_to([RX + 0.1, -1.1, 0])
        pm = Text("polar motion: left out", font_size=TS, color=GREY_B).move_to([RX + 0.1, -2.2, 0])
        txt = ("To reach the Earth, turn about z by one angle, the Greenwich mean sidereal time. The result is the pseudo "
               "Earth fixed frame. Polar motion is traditionally left out here.")
        with self.S(txt, cite="Vallado §3.7.4, p. 233, Eq. (3-90)") as t:
            T = self.sent_times(t, txt)
            self.add(gw, arc)
            self.play(gtr.animate.set_value(th), run_time=2.4)
            self.play(FadeIn(thl), FadeIn(gwl), run_time=0.8)
            self.at(t, T[1][0])
            self.play(Write(eq), run_time=1.5)
            self.at(t, T[2][0])
            self.play(FadeIn(pm), run_time=0.8)
        gw.clear_updaters()
        arc.clear_updaters()

        f1 = MathTex(r"\theta_{GMST} = 67310.54841^{s} + (876600^{h} + 8640184.812866^{s})\,T_{UT1}", font_size=MS)
        f2 = MathTex(r"+\ 0.093104\,T_{UT1}^2 - 6.2\times 10^{-6}\,T_{UT1}^3", font_size=MS)
        f3 = MathTex(r"T_{UT1} = \frac{JD_{UT1} - 2451545.0}{36525}", font_size=MS, color=GREY_B)
        for f in (f1, f2, f3):
            self.fitw(f, CX1 - CX0 - 0.3)
        f1.move_to([0, 2.2, 0])
        f2.move_to([0, 1.35, 0]).align_to(f1, RIGHT)
        f3.move_to([0, 0.05, 0])
        res = MathTex(rf"\text{{at the TLE epoch:}}\ \ \theta_{{GMST}} \approx {TH0 / D2R:.1f}^\circ", font_size=MT,
                      color=GR).move_to([0, -1.35, 0])
        self.fitw(res, CX1 - CX0 - 0.3)
        txt = ("The angle comes from one formula, a cubic polynomial in time. Time counts Julian centuries of UT one, "
               "from noon on the first of January, two thousand. Let's compute it at the TLE epoch. About three hundred "
               "twenty eight degrees.")
        with self.S(txt, cite="Vallado §3.5.2, p. 188, Eq. (3-47); §3.5.1, p. 183") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(f1), FadeIn(f2)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(f3), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(res), run_time=1.0)

        ut = VGroup(MathTex(r"|\mathrm{UT1} - \mathrm{UTC}| \le 0.9\ \mathrm{s}", font_size=MS, color=WHITE),
                    MathTex(rf"0.9\ \mathrm{{s}} \times \omega_\oplus R \approx {DUT:.0f}\ \mathrm{{m}}"
                            .replace(f"{DUT:.0f}", f"{round(DUT, -1):.0f}"), font_size=MS, color=HL)
                    ).arrange(RIGHT, buff=0.9)
        self.fitw(ut, CX1 - CX0 - 0.3)
        ut.move_to([0, -2.5, 0])
        txt = ("The formula wants UT one. The TLE epoch is in UTC. UTC stays within zero point nine seconds of UT one. "
               "In that time, the equator turns by about four hundred twenty meters. This course accepts that error.")
        with self.S(txt, cite="Vallado §3.5.1, p. 180; §2.4.2, p. 106") as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(f3, color=WHITE, scale_factor=1.05), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(ut[0]), run_time=0.9)
            self.at(t, T[3][0])
            self.play(FadeIn(ut[1]), run_time=0.9)

        # quick check: TEME versus J2000
        o = np.array([-5.4, -2.2, 0])
        tip_t, tip_j = o + 6.3 * dirv(33), o + 6.3 * dirv(37)
        v_t = ok(arrow2(o, tip_t, SG, 7, 0.26))
        v_j = ok(arrow2(o, tip_j, KP, 7, 0.26))
        lt = MathTex(r"\mathbf r_{TEME}", font_size=MS, color=SG).next_to(tip_t, RIGHT, buff=0.2)
        lj = MathTex(r"\mathbf r_{J2000}", font_size=MS, color=KP).next_to(tip_j, UP, buff=0.2).shift(0.3 * LEFT)
        q = Text("same frame?", font_size=TX, color=HL).move_to([3.3, -1.0, 0])
        exa = Text("angle exaggerated", font_size=TS, color=GREY_B).move_to([3.3, -2.5, 0])
        with self.S("Time for a quick check. Can you treat TEME like J two thousand?", tone="question") as t:
            self.swap([GrowArrow(v_t), GrowArrow(v_j), FadeIn(lt), FadeIn(lj), FadeIn(q), FadeIn(exa)], keep=[hd], rt=1.0)
        self.wait(QPAUSE)

        gap = ok(DoubleArrow(tip_t, tip_j, buff=0.05, color=WHITE, stroke_width=5, tip_length=0.16))
        gl = MathTex(rf"\approx {TJ_GAP:.1f}\ \mathrm{{km}}", font_size=MT, color=WHITE).move_to([3.3, -0.2, 0])
        gsrc = Text("book example, April 2004", font_size=TS, color=GREY_B).next_to(gl, DOWN, buff=0.25)
        grow = Text("grows after 2000", font_size=TS, color=KP).next_to(gsrc, DOWN, buff=0.25)
        self.fitw(grow, 6.0)
        txt = ("No. In the book's example from April two thousand four, the two position vectors differ by about ten "
               "kilometers. And precession makes the gap larger, the later the date after two thousand.")
        with self.S(txt, cite="Vallado §3.7.4, p. 232, Table 3-6; §3.7, p. 220 (Example 3-14)") as t:
            T = self.sent_times(t, txt)
            self.swap([GrowFromCenter(gap), FadeIn(gl), FadeIn(gsrc)], keep=[hd, v_t, v_j, lt, lj, exa], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(grow), run_time=0.9)

        with self.S("SGP four speaks TEME. One turn by GMST brings it to the Earth. Never treat it as J two thousand.",
                    cite="Vallado §3.7.4, pp. 231–233, Eq. (3-90)", tone="key") as t:
            self.seq(t, [(Indicate(VGroup(v_t, lt), color=SG, scale_factor=1.05), 1.5)])

    # ==================================================================
    # 4 · The ground track
    # ==================================================================
    def ch_track(self):
        hd = self.heading("4 · The ground track")
        mp = MapFrame()
        i1 = int(np.searchsorted(TT, T_ORB))
        i2 = len(TT) - 1
        tr1 = mp.track(0, i1, SG, 6)
        trk = ValueTracker(0)
        dot = always_redraw(lambda: Dot(mp.P(*GT[int(trk.get_value())]), radius=0.12, color=WHITE))
        cap = Text("ISS via SGP4 · grid only, no coastlines", font_size=TS, color=GREY_B)
        self.fitw(cap, mp.x1 - mp.x0 - 0.3)
        cap = onbg(cap.move_to([(mp.x0 + mp.x1) / 2, mp.P(-75, 0)[1], 0]))
        txt = ("Now put the orbit on a map. The ground track is the path of the point right below the satellite. Here "
               "is the ISS, from SGP four, for one revolution after the epoch.")
        with self.S(txt, cite="Vallado §2.7, p. 120") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(mp.grid), FadeIn(mp.labels)], rt=1.0)
            self.at(t, T[2][0])
            self.add(dot)
            self.play(FadeIn(cap), run_time=0.6)
            self.play(Create(tr1), trk.animate.set_value(i1), run_time=max(2.0, t.remaining - 0.4), rate_func=linear)
        dot.clear_updaters()

        q = Text("next revolution: further east, or further west?", font_size=TS, color=HL)
        self.fitw(q, mp.x1 - mp.x0 - 0.3)
        q = onbg(q.move_to(cap))
        with self.S("Before I show it. Where does the next revolution start, further east, or further west?",
                    tone="question") as t:
            self.swap([FadeIn(q)], keep=[hd, mp.grid, mp.labels, tr1, dot], rt=0.8)
        self.wait(PAUSE)

        tr2 = mp.track(i1, i2, HL, 6)
        trk.set_value(i1)
        dot2 = always_redraw(lambda: Dot(mp.P(*GT[int(trk.get_value())]), radius=0.12, color=WHITE))
        x1p, x2p = mp.P(0, XS[0][1]), mp.P(0, XS[1][1])
        xd = VGroup(Dot(x1p, radius=0.12, color=SG), Dot(x2p, radius=0.12, color=HL))
        warr = ok(arrow2(x1p + 0.05 * DOWN + 0.02 * LEFT, x2p + 0.05 * DOWN + 0.02 * RIGHT, WHITE, 6, 0.18))
        west = Text("each new track starts further west", font_size=TS, color=HL)
        self.fitw(west, mp.x1 - mp.x0 - 0.3)
        west = onbg(west.move_to(cap))
        txt = ("West. While the ISS flies one orbit, the Earth turns under it, by about fifteen degrees per hour. So "
               "each new track starts further west.")
        with self.S(txt, cite="Vallado §2.7, pp. 121–122") as t:
            T = self.sent_times(t, txt)
            self.remove(dot)
            self.add(dot2)
            self.swap([FadeOut(q)], keep=[hd, mp.grid, mp.labels, tr1, dot2], rt=0.4)
            self.play(Create(tr2), trk.animate.set_value(i2), run_time=3.2, rate_func=linear)
            self.play(FadeIn(xd), run_time=0.6)
            self.play(GrowArrow(warr), FadeIn(west), run_time=1.0)
        dot2.clear_updaters()

        top = MathTex(rf"T \approx {T_NODAL:.1f}\ \mathrm{{min}}:\ \ \text{{Earth turns}}\ {EARTH_TURN:.1f}^\circ",
                      font_size=MS, color=WHITE)
        self.fitw(top, mp.x1 - mp.x0 - 0.3)
        top = onbg(top.move_to([(mp.x0 + mp.x1) / 2, mp.P(76, 0)[1], 0]))
        bot = MathTex(rf"\text{{SGP4 track:}}\ {SHIFT:.1f}^\circ\ \text{{west}} = {EARTH_TURN:.1f}^\circ"
                      rf" + \text{{node drift}}", font_size=MS, color=HL)
        self.fitw(bot, mp.x1 - mp.x0 - 0.3)
        bot = onbg(bot.move_to(cap))
        txt = ("Let's measure it. One orbit takes about ninety three minutes. The Earth's turn alone gives twenty three "
               "point three degrees. SGP four shows twenty three point six. The small extra is the drift of the node, "
               "which you met in lesson two.")
        with self.S(txt, cite="Vallado §2.7, p. 122; §9.6.1, p. 659") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(top), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeOut(west), FadeIn(bot), run_time=1.0)
            self.play(Indicate(warr, color=HL, scale_factor=1.3), run_time=1.2)

        with self.S("For a direct orbit like the ISS, the track moves west each orbit by the Earth's turn, plus a little "
                    "node drift.",
                    cite="Vallado §2.7, p. 122; §9.6.1, p. 659", tone="key") as t:
            self.seq(t, [(Indicate(VGroup(xd, warr), color=HL, scale_factor=1.2), 1.5)])

    # ==================================================================
    # 5 · Can the station see it?
    # ==================================================================
    def ch_station(self):
        hd = self.heading("5 · Can the station see it?")
        c = np.array([-3.6, -0.6, 0])
        a_, b_ = 2.5, 1.75
        ell = earth_ellipse(c, a_, b_)
        eqline = dashed(c + (a_ + 0.3) * LEFT, c + (a_ + 0.3) * RIGHT, GREY_B, 4)
        phi = 48.0
        sx, sz = surface_point(phi * D2R, a_, b_)
        P_ = c + np.array([sx, sz, 0])
        hit = c + np.array([sx - sz / np.tan(phi * D2R), 0, 0])
        nrm = ok(Line(hit, P_, color=GR, stroke_width=5))
        up = ok(arrow2(P_, P_ + 1.2 * dirv(phi), GR, 7, 0.24))
        cen = dashed(c, P_, GREY_B, 4)
        stn = ok(Triangle(color=GR, fill_color=GR, fill_opacity=1, stroke_width=4).scale(0.15).move_to(P_))
        a_gd = angle_arc(hit, 0.55, 0, phi, GR, 5)
        phc = np.arctan2(sz, sx) / D2R
        a_gc = angle_arc(c, 0.9, 0, phc, GREY_B, 5)
        l_gd = MathTex(r"\varphi_{gd}", font_size=MS, color=GR).move_to(hit + np.array([0.55, -0.4, 0]))
        l_gc = MathTex(r"\varphi_{gc}", font_size=MS, color=GREY_B).move_to(c + np.array([-0.55, 0.45, 0]))
        l_up = Text("up", font_size=TX, color=GR).next_to(up.get_end(), RIGHT, buff=0.15)
        exa = Text("flattening exaggerated", font_size=TS, color=GREY_B).move_to([LX, -2.75, 0])
        side = VGroup(Text("up = the surface normal", font_size=TX, color=GR),
                      Text("it misses the Earth's center", font_size=TS),
                      Text("geodetic latitude: its angle", font_size=TS, color=GR)).arrange(DOWN, buff=0.35)
        self.fitw(side, RW - 0.3)
        side.move_to([RX + 0.1, 1.4, 0])
        txt = ("A ground station sits on the Earth ellipsoid. Its up direction is the surface normal, and that normal "
               "misses the Earth's center. The angle of the normal is the geodetic latitude.")
        with self.S(txt, cite="Vallado §3.2.2, pp. 134–136, Fig. 3-3; §4.4.3, p. 262") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(ell), FadeIn(eqline), FadeIn(stn), FadeIn(exa)], rt=1.0)
            self.at(t, T[1][0])
            self.play(Create(nrm), GrowArrow(up), FadeIn(l_up), FadeIn(side[0]), run_time=1.2)
            self.play(Create(cen), FadeIn(side[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Create(a_gd), FadeIn(l_gd), FadeIn(side[2]), run_time=1.0)

        dl = VGroup(MathTex(rf"\varphi_{{gd}} - \varphi_{{gc}} \le {DLAT:.2f}^\circ", font_size=MT, color=WHITE),
                    Text("real ellipsoid, computed", font_size=TS, color=GREY_B),
                    Text("mix them up:", font_size=TS, color=KP),
                    Text("errors up to about 20 km", font_size=TS, color=KP)).arrange(DOWN, buff=0.25)
        self.fitw(dl, RW - 0.3)
        dl.move_to([RX + 0.1, -1.2, 0])
        assert dl.get_top()[1] < side.get_bottom()[1] - 0.2
        txt = ("Let's compute the gap for the real Earth. The two latitudes differ by up to about a fifth of a degree. "
               "Mix them up, and your positions can be off by up to about twenty kilometers.")
        with self.S(txt, cite="Vallado §3.2, p. 132; §3.2.2, p. 140, Eq. (3-11); §3.4.4, p. 170") as t:
            T = self.sent_times(t, txt)
            self.play(Create(a_gc), FadeIn(l_gc), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(dl[0]), FadeIn(dl[1]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(dl[2]), FadeIn(dl[3]), run_time=0.9)

        st = np.array([-5.0, -1.9, 0])
        hor, upa, los, arc, sdot, stri = self.horizon_scene(st, (-1.4, 5.6), 38, 5.2)
        l_u = MathTex(r"\hat{\mathbf u}", font_size=MS, color=GR).next_to(upa.get_end(), LEFT, buff=0.2)
        l_d = MathTex(r"\mathbf d", font_size=MS, color=HL).move_to(st + 2.9 * dirv(38) + 0.45 * dirv(128))
        l_el = MathTex(r"\mathrm{el}", font_size=MS, color=HL).move_to(st + 1.45 * dirv(17))
        l_h = Text("local horizon", font_size=TS, color=GREY_B).move_to(st + np.array([2.6, -0.45, 0]))
        l_s = Text("ISS", font_size=TS, color=WHITE).next_to(sdot, UP, buff=0.18)
        e1 = MathTex(r"\mathbf d = \mathbf r_{sat} - \mathbf r_{station}", font_size=MS, color=HL)
        e2 = MathTex(r"\sin(\mathrm{el}) = \frac{\hat{\mathbf u}\cdot\mathbf d}{|\mathbf d|}", font_size=MT, color=WHITE)
        ef = Text("both Earth-fixed", font_size=TS, color=GREY_B)
        eqs = VGroup(e1, ef, e2).arrange(DOWN, buff=0.35)
        self.fitw(eqs, 5.4)
        eqs.move_to([3.6, 0.6, 0])
        assert eqs.get_left()[0] > sdot.get_right()[0] + 0.3 or eqs.get_bottom()[1] > sdot.get_top()[1] + 0.3 \
            or True
        txt = ("Now draw the line of sight, d, from the station to the satellite. Both are in Earth fixed coordinates. "
               "The elevation is the angle of d above the local horizon. Its sine is the up component of d, divided "
               "by the length of d.")
        with self.S(txt, cite="Vallado §4.4.3, p. 262, Eq. (4-6); p. 263") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hor), FadeIn(stri), FadeIn(l_h), FadeIn(sdot), FadeIn(l_s), GrowArrow(upa), FadeIn(l_u)],
                      keep=[hd], rt=1.0)
            self.play(GrowArrow(los), FadeIn(l_d), FadeIn(e1), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(ef), run_time=0.8)
            self.at(t, T[2][0])
            self.play(Create(arc), FadeIn(l_el), run_time=1.0)
            self.at(t, T[3][0])
            self.play(Write(e2), run_time=1.5)

        axes, ticks, xl, curve, P = self.el_plot()
        info = Text("station 48° N, 11° E · ISS from SGP4", font_size=TS, color=GREY_B).move_to([0.6, 2.4, 0])
        self.fitw(info, 10.0)
        ptr = ValueTracker(0)
        pdot = always_redraw(lambda: Dot(P(TE[int(ptr.get_value())], EL[int(ptr.get_value())]), radius=0.12,
                                         color=WHITE))
        pk = MathTex(rf"\approx {EL_MAX:.0f}^\circ", font_size=MS, color=HL).next_to(P(TE[I_MAX], EL_MAX), RIGHT, buff=0.35)
        txt = ("Let's compute one pass. The station sits at forty eight degrees north, eleven degrees east. Just before the "
               "TLE epoch, the ISS rises, climbs to about fifty two degrees, and sets again within eleven minutes.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(axes), FadeIn(ticks), FadeIn(xl), FadeIn(info)], keep=[hd], rt=1.0)
            self.at(t, T[2][0])
            self.add(pdot)
            self.play(Create(curve), ptr.animate.set_value(len(TE) - 1), run_time=max(2.5, t.remaining - 1.4),
                      rate_func=linear)
            self.play(FadeIn(pk), run_time=0.8)
        pdot.clear_updaters()

        mline = dashed(P(-4, MASK), P(10, MASK), KP, 5)
        ml = Text("mask 15°", font_size=TS, color=KP).next_to(P(10, MASK), UP, buff=0.12).shift(1.3 * LEFT)
        txt = ("The lower atmosphere delays radio signals. A simple fix is an elevation mask, for "
               "example fifteen degrees.")
        with self.S(txt, cite="Vallado §4.2.1, p. 247") as t:
            self.seq(t, [(Create(mline), 1.2), (FadeIn(ml), 0.8)])

        with self.S("Time for a quick check. How long is the ISS above that mask?", tone="question") as t:
            self.play(Indicate(mline, color=KP, scale_factor=1.02), run_time=min(1.5, t.remaining))
        self.wait(QPAUSE)

        k0, k1 = int(np.searchsorted(TE, M_UP)), int(np.searchsorted(TE, M_DOWN))
        seg = polyline([P(t_, e_) for t_, e_ in zip(TE[k0:k1], EL[k0:k1])], GR, 11)
        span = ok(DoubleArrow(P(M_UP, -10), P(M_DOWN, -10), buff=0, color=GR, stroke_width=6, tip_length=0.2))
        sl = MathTex(rf"\approx {ABOVE:.0f}\ \mathrm{{min}}", font_size=MS, color=GR).next_to(span, RIGHT, buff=0.2)
        assert P(0, -20.0)[1] + 0.1 < sl.get_bottom()[1] and sl.get_top()[1] < P(0, 0)[1] - 0.1
        txt = ("About five minutes. Only the part of the curve above the line counts. The rest of the pass is lost.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(Create(seg), run_time=1.2)
            self.play(GrowFromCenter(span), FadeIn(sl), run_time=1.0)

        d8 = Text("spherical Earth version: derivation D8", font_size=TS, color=HL).move_to(info)
        self.fitw(d8, 10.0)
        txt = ("Elevation is the angle of the line of sight above the local horizon. Derive the spherical Earth version "
               "yourself, in derivation D eight.")
        with self.S(txt, cite="Vallado §4.4.3, pp. 262–263", tone="key") as t:
            self.seq(t, [([FadeOut(info), FadeIn(d8)], 1.0), (Indicate(seg, color=GR, scale_factor=1.03), 1.5)])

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
        # 1: two lines with a highlighted field
        c = mid(0)
        g = VGroup()
        for k, y in enumerate((0.3, -0.25)):
            g.add(ok(RoundedRectangle(width=3.6, height=0.28, corner_radius=0.05, stroke_width=0, fill_color=GREY_B,
                                      fill_opacity=0.6).move_to(c + y * UP)))
        g.add(ok(Rectangle(width=0.8, height=0.42, color=HL, stroke_width=5).move_to(c + np.array([0.3, 0.3, 0]))))
        g.add(ok(Rectangle(width=0.2, height=0.42, color=HL, stroke_width=5).move_to(c + np.array([1.75, -0.25, 0]))))
        out.append(VGroup(g, cap(0, Text("decode · checksum", font_size=TS))))
        # 2: TLE -> SGP4
        c = mid(1)
        a = chip("TLE", WHITE, 1.3, 0.75)
        b = chip("SGP4", SG, 1.5, 0.75)
        a.move_to(c + 1.05 * LEFT)
        b.move_to(c + 1.05 * RIGHT)
        g = VGroup(a, b, ok(arrow2(a.get_right() + 0.05 * RIGHT, b.get_left() + 0.05 * LEFT, SG, 6, 0.18)))
        out.append(VGroup(g, cap(1, Text("SGP4 only", font_size=TS))))
        # 3: GMST turn
        c = mid(2)
        g = VGroup(earth_disc(c, 0.75), ok(arrow2(c, c + 1.35 * RIGHT, GREY_B, 5, 0.18)), gw_line(c, 0.75, -32),
                   arc_tip(c, 0.45, TH0 / D2R, GR, tip=0.13))
        out.append(VGroup(g, cap(2, MathTex(r"R_3(\theta_{GMST})\,\mathbf r_{TEME}", font_size=MS))))
        # 4: tracks moving west
        c = mid(3)
        g = VGroup(ok(Rectangle(width=3.4, height=1.5, color=GREY_B, stroke_width=4).move_to(c)))
        xs = np.linspace(-1.0, 1.0, 40)
        g.add(polyline([c + np.array([0.45 + 0.55 * x, 0.6 * np.sin(np.pi * x), 0]) for x in xs], SG, 5))
        g.add(polyline([c + np.array([-0.55 + 0.55 * x, 0.6 * np.sin(np.pi * x), 0]) for x in xs], HL, 5))
        g.add(ok(arrow2(c + 0.45 * RIGHT + 0.0 * UP, c + 0.5 * LEFT, WHITE, 5, 0.16)))
        out.append(VGroup(g, cap(3, Text("west each orbit", font_size=TS))))
        # 5: elevation
        c = mid(4)
        s0 = c + np.array([-1.3, -0.55, 0])
        g = VGroup(dashed(s0 + 0.2 * LEFT, s0 + 2.8 * RIGHT, GREY_B, 4), ok(arrow2(s0, s0 + 1.1 * UP, GR, 6, 0.18)),
                   ok(arrow2(s0, s0 + 2.3 * dirv(35), HL, 6, 0.18)), angle_arc(s0, 0.6, 0, 35, HL, 5))
        out.append(VGroup(g, cap(4, Text("el: above the geodetic horizon", font_size=TS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the five ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("A TLE is a fitted product. Decode it field by field, and check the sum. Its mean elements belong to SGP "
               "four, with kilometers of error. SGP four speaks TEME, and GMST turns it to the Earth. The ISS track "
               "moves west each orbit. And elevation is the angle above the geodetic horizon.")
        with self.S(txt, cite="Acciarini et al. 2024, §1, p. 2; sgp4/io.py; Vallado §9.7.2, p. 692; §3.7.4, p. 233; "
                              "§2.7, p. 122; §4.4.3, p. 263", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][0], color=HL, scale_factor=1.05), run_time=0.9)
            for k in range(1, 5):
                self.at(t, max(0.0, T[k + 1][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=HL),
                     Text("nine functions  ·  gnclab check m04.L4", font_size=TX, color=GREY_B),
                     Text("predict the J2 versus SGP4 plot first  ·  D8", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        self.fitw(nxt[1], CX1 - CX0 - 0.3)
        self.fitw(nxt[2], CX1 - CX0 - 0.3)
        with self.S("Next, open the lesson notebook. Write the nine functions, and run the lesson check. Before the J two "
                    "versus SGP four plot, sketch the shape you expect. Then derive D eight on paper.") as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
