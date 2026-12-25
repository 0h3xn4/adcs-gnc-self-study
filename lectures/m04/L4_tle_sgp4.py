"""m04.L4 - TLEs, SGP4 and ground tracks: the pictures.

The words are in L4_tle_sgp4.script.md. Each method ``p_<chapter>_<n>`` draws
one passage of it (see gnclab/lecture_kit.py). Every number on screen is
computed here from the same values that the script speaks, and is asserted.

The TLE is the ISS element set printed in the documentation of the sgp4 package
(2.27, "Usage"). The lecture says so.

Examiner rule: this lecture gives the checksum rule but adds up no checksum, it
decodes only the fields of the TLE on the screen, it gives no semi-major axis
from the mean motion and no longitude from a right ascension and GMST (drills),
it shows neither the elevation nor the coverage formula for a round Earth
(derivation D8), and it does not say how the difference between J2 and SGP4
looks over time (the learner predicts that first).
Sources: L4_tle_sgp4.sources.md.
"""

from datetime import datetime, timedelta

from manim import *
import numpy as np
from sgp4.api import WGS72, Satrec
from sgp4.io import compute_checksum
from sgp4.propagation import gstime

from gnclab.lecture_attitude import *
from gnclab.lecture_belt import *
from gnclab.lecture_bodies import *
from gnclab.lecture_kit import *
from gnclab.lecture_land import LAND_OUTLINES
from gnclab.lecture_orbits import *

D = PI / 180
WE = 7.292115e-5                                                     # rad/s
MONO = "DejaVu Sans Mono"
SKY, SEA, THC = "#9fd8ff", "#10233d", "#ffb454"          # the air, the oceans, the angle of the Earth

# ---------------------------------------------------------------------------- the element set
L1 = "1 25544U 98067A   19343.69339541  .00001764  00000-0  38792-4 0  9991"
L2 = "2 25544  51.6439 211.2001 0007417  17.6667  85.6398 15.50103472202482"
assert len(L1) == len(L2) == 69 and all(compute_checksum(q) == int(q[68]) for q in (L1, L2))
SAT = Satrec.twoline2rv(L1, L2, WGS72)
assert SAT.method == "n" and L1[53:61] == " 38792-4" and abs(SAT.bstar - .38792e-4) < 1e-12 and SAT.ecco == .0007417
EPOCH = datetime(2019, 1, 1) + timedelta(days=343.69339541 - 1)
assert EPOCH.strftime("%d %b %Y %H:%M") == "09 Dec 2019 16:38"
assert round(1440 / 15.5) == 93 and round(1440 / 15.50103472, 1) == 92.9
JD0 = SAT.jdsatepoch + SAT.jdsatepochF
DAY = 86400.0


def rv(t, s=SAT):
    """Position and velocity (TEME, km and km/s) t seconds after the epoch."""
    e, r, v = s.sgp4(s.jdsatepoch, s.jdsatepochF + t / DAY)
    assert e == 0
    return np.array(r), np.array(v)


R0, V0 = rv(0)
assert round(1e-4 * D * np.linalg.norm(R0) * 1e3) == 12 and 7.6 < np.linalg.norm(V0) < 7.7


def kepler_state():
    """The mean elements used as if they were osculating (two-body formulas, WGS-72 value of mu)."""
    mu, e = 398600.8, SAT.ecco
    a = (mu / (SAT.no_kozai / 60) ** 2) ** (1 / 3)
    E = SAT.mo
    for _ in range(30):
        E = SAT.mo + e * np.sin(E)
    r = np.array([a * (np.cos(E) - e), a * np.sqrt(1 - e * e) * np.sin(E), 0])
    return R3(SAT.nodeo).T @ R1(SAT.inclo).T @ R3(SAT.argpo).T @ r


_h = unit(np.cross(R0, V0))
_o = kepler_state() - R0
OFF = np.linalg.norm(_o)
OFF_R, OFF_I = _o @ unit(R0), _o @ np.cross(_h, unit(R0))
assert (round(OFF, 1), round(OFF_R, 1), round(OFF_I, 1)) == (7.6, 6.8, -2.5)

TS_ = np.arange(0, 3 * 5570.0, 60)
_a = np.array([1 / (2 / np.linalg.norm(r) - v @ v / 398600.8) for r, v in map(rv, TS_)])
OSC = _a - _a.mean()
assert round(np.ptp(OSC)) == 12


# ---------------------------------------------------------------------------- from TEME to the ground
def gmst(jd):
    T = (jd - 2451545) / 36525
    return (67310.54841 + (876600 * 3600 + 8640184.812866) * T + .093104 * T ** 2 - 6.2e-6 * T ** 3) % DAY / 240 * D


TH0 = gmst(JD0)
assert abs(TH0 - gstime(JD0)) < 1e-9 and round(TH0 / D, 1) == 327.8
F_ = 1 / 298.257223563
E2 = F_ * (2 - F_)


def ecef(t):
    return R3(gmst(JD0 + t / DAY)) @ rv(t)[0]


def geo(r):
    """Geodetic latitude, longitude (degrees) and height (km)."""
    p = np.hypot(r[0], r[1])
    q = np.arctan2(r[2], p)
    for _ in range(8):
        N = RE / np.sqrt(1 - E2 * np.sin(q) ** 2)
        q = np.arctan2(r[2] + N * E2 * np.sin(q), p)
    return q / D, np.arctan2(r[1], r[0]) / D, p / np.cos(q) - N


def site(lat, lon, h):
    """Position (km) and the direction straight up."""
    la, lo = lat * D, lon * D
    N = RE / np.sqrt(1 - E2 * np.sin(la) ** 2)
    up = np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])
    return up * np.array([N + h, N + h, N * (1 - E2) + h]), up


POS, UPV = site(48, 11, .5)


def elevation(t):
    """Elevation (degrees) and distance (km) from the antenna."""
    d = ecef(t) - POS
    n = np.linalg.norm(d)
    return np.arcsin(d @ UPV / n) / D, n


GT = np.arange(0, DAY, 30)
GG = np.array([geo(ecef(t)) for t in GT])
UPX = []                                                             # crossings of the equator to the north: (s, longitude)
for k in np.flatnonzero((GG[:-1, 0] < 0) & (GG[1:, 0] >= 0)):
    q = -GG[k, 0] / (GG[k + 1, 0] - GG[k, 0])
    UPX.append((GT[k] + 30 * q, GG[k, 1] + q * ((GG[k + 1, 1] - GG[k, 1] + 180) % 360 - 180)))
X0, X1 = UPX[0], UPX[1]
TURN = X1[0] - X0[0]
assert (round(X0[1], 1), round(X1[1])) == (-133.4, -157) and round(X0[1] - X1[1], 1) == 23.6 and round(TURN / 60, 1) == 92.8
assert round(TURN * WE / D, 1) == 23.3 and round(5 / 15.5, 1) == .3 and len(UPX) == 15 and round(23.6 * D * RE, -2) == 2600
assert round(GG[:, 0].max(), 1) == 51.8 and round((53.55 - 51.8) * 111.2, -1) == 190
assert round(np.degrees(np.max([q - np.arctan((1 - E2) * np.tan(q)) for q in np.linspace(.01, 1.5, 500)])), 2) == .19
_t, _j = np.array([5094.18016210, 6127.64465950, 6380.34453270]), np.array([5102.5096, 6123.01152, 6378.1363])
assert round(np.linalg.norm(_t - _j), 1) == 9.8                       # Vallado, Table 3-6: TEME and J2000

PT = np.arange(-180, 540, 2.0)
PE, PD = np.array([elevation(t) for t in PT]).T
_on = np.flatnonzero(PE > 0)
_c = lambda i: PT[i] - PE[i] * 2 / (PE[i + 1] - PE[i])                # the time between two samples at which the elevation is zero
RISE, SET, TOP_ = _c(_on[0] - 1), _c(_on[-1]), PT[PE.argmax()]
assert (EPOCH + timedelta(seconds=RISE + 30)).strftime("%H:%M") == "16:36" and 2300 < np.interp(RISE, PT, PD) < 2400
assert round((SET - RISE) / 60, 1) == 10.8 and round(PE.max()) == 52 and round(PD.min(), -1) == 520
assert round(np.interp(0, PT, PE)) == 13 and round(-RISE / 60, 1) == 2.5 and round(TOP_ / 60, 1) == 2.9
MASKED = np.count_nonzero(PE > 15) * 2 / 60
assert 5.1 < MASKED < 5.3 and MASKED < .5 * (SET - RISE) / 60
DT = np.arange(-600, DAY - 600, 20)
DE = np.array([elevation(t)[0] for t in DT])


def passes(limit):
    on = DE > limit
    a, b = np.flatnonzero(on[1:] & ~on[:-1]), np.flatnonzero(~on[1:] & on[:-1])
    return [(DT[i], DT[j]) for i, j in zip(a, b)]


ALL = passes(0)
assert len(ALL) == 7 and round((ALL[2][0] - ALL[1][1]) / 3600) == 15 and all(5000 < b[0] - a[0] < 6200 for a, b in zip(ALL[2:], ALL[3:]))
assert round(np.count_nonzero(DE > 0) / 3) == 70 and round(np.count_nonzero(DE > 15) / 3) == 26


class Lecture(BeltPictures, OrbitPictures, BodyPictures, AttitudePictures, ScriptedLecture):
    LEADS = {
        "time.10": "where does B* come from?",
    }

    # ============================================================ shared pictures
    def tle(self, marks=(), y=(1.45, .8), both=True):
        """The two lines, as wide as the picture. marks: (line, first column, last column, colour)."""
        g = VGroup()
        pos = {}
        for k, s in ((1, L1), (2, L2)):
            if not both and k not in [m[0] for m in marks]:
                continue
            m = Text(s, font=MONO, font_size=23).move_to([0, y[k - 1], 0])
            x0, x1 = m[0].get_x(), m[-1].get_x()
            pos[k] = lambda c, x0=x0, x1=x1: x0 + (c - 1) * (x1 - x0) / 68
            for c, glyph in zip([c for c in range(69) if s[c] != " "], m):
                for q in marks:
                    if q[0] == k and q[1] <= c + 1 <= q[2]:
                        glyph.set_color(q[3])
            g.add(m)
        for q in marks:
            a, b = pos[q[0]](q[1]) - .13, pos[q[0]](q[2]) + .13
            r = Rectangle(width=b - a, height=.46, color=q[3], stroke_width=4).move_to([(a + b) / 2, y[q[0] - 1], 0])
            g.add(r)
        for m in g:
            m.audit_ok = True                                         # small on purpose: the large copy of a field is below
        return g

    def big(self, s, x, y, size=60, c=VEC):
        return Text(s, font=MONO, font_size=size, color=c).move_to([x, y, 0])

    def field(self, t, line, a, b, cue, name, value, vcue, c=VEC, col=None):
        """One field: marked in the lines, large with its columns, then its name and its meaning."""
        s = (L1, L2)[line - 1][a - 1:b].strip()
        self.show([FadeIn(self.tle([(line, a, b, c)]))], rt=.5)
        t.at(cue, FadeIn(self.big(s, -3.4, -.7, 62, c)), FadeIn(T(f"line {line}, columns {a}–{b}", -3.4, -1.7, 34, GREY_B)), FadeIn(T(name, 3.3, -.4, 42)))
        if value:
            t.at(vcue, FadeIn(value if not isinstance(value, str) else T(value, 3.3, -1.4, 46, c)))

    def wmap(self, lon=(-180, 180), lat=(-70, 75), w=12.6, o=(0, -.55)):
        """A flat map (longitude to the right, latitude up). Returns the picture and a function (lon, lat) -> point."""
        h = w * (lat[1] - lat[0]) / (lon[1] - lon[0])
        o = np.array([o[0], o[1], 0.0])

        def P(x, y):
            return o + np.array([w * ((x - lon[0]) / (lon[1] - lon[0]) - .5), h * ((y - lat[0]) / (lat[1] - lat[0]) - .5), 0])
        g = VGroup(Rectangle(width=w, height=h, color=LAND, fill_color=SEA, fill_opacity=1, stroke_width=3).move_to(o))
        for Q in LAND_OUTLINES:
            Q = np.array(Q, float)
            step = np.roll(Q, -1, 0) - Q
            q = np.concatenate([a + np.linspace(0, 1, max(2, int(np.hypot(*b))), endpoint=False)[:, None] * b for a, b in zip(Q, step)])
            if q[:, 0].max() < lon[0] or q[:, 0].min() > lon[1] or q[:, 1].max() < lat[0] or q[:, 1].min() > lat[1]:
                continue
            g.add(Polygon(*[P(np.clip(x, *lon), np.clip(y, *lat)) for x, y in q], color=GROUND, fill_color=GROUND, fill_opacity=.75, stroke_width=0))
        dx = 30 if lon[1] - lon[0] > 100 else 10
        for x in np.arange(np.ceil(lon[0] / dx) * dx, lon[1] + 1, dx):
            g.add(Line(P(x, lat[0]), P(x, lat[1]), color=LAND, stroke_width=1.5))
        for y in np.arange(np.ceil(lat[0] / dx) * dx, lat[1] + 1, dx):
            g.add(Line(P(lon[0], y), P(lon[1], y), color=LAND, stroke_width=3 if y == 0 else 1.5))
        for m in g.get_family():
            m.audit_ok = True
        g.audit_ok = True
        return g, P

    def track(self, P, t0, t1, color=VC, sw=6, n=None):
        """The ground track of the station between two times (s), cut at the edge of the map."""
        q = [geo(ecef(x))[1::-1] for x in np.linspace(t0, t1, n or max(8, int((t1 - t0) / 45)))]
        runs = [[q[0]]]
        for a, b in zip(q, q[1:]):
            if abs(b[0] - a[0]) > 180:
                e = 180 if a[0] > 0 else -180
                y = a[1] + (b[1] - a[1]) * (e - a[0]) / (b[0] - a[0] + 2 * e)
                runs[-1].append((e, y))
                runs.append([(-e, y)])
            runs[-1].append(b)
        return VGroup(*[VMobject(color=color, stroke_width=sw).set_points_as_corners([P(*x) for x in r]) for r in runs])

    def rows(self, t, items, x=0.0, y=1.1, dy=1.1, size=46):
        """One line of text per cue: (cue, words, colour)."""
        for k, (cue, s, c) in enumerate(items):
            t.at(cue, FadeIn(T(s, x, y - dy * k, size, c)))

    def antenna(self, at, k=1.0, turn=.6):
        dish = VGroup(Arc(.42, PI, PI, color=GREY_A, stroke_width=7), Line([-.42, 0, 0], [.42, 0, 0], color=GREY_A, stroke_width=5), Line([0, -.42, 0], [0, .3, 0], color=GREY_A, stroke_width=4)).rotate(-turn, about_point=[0, -.3, 0])
        return VGroup(Line([-.3, -.9, 0], [0, -.35, 0], color=GREY_A, stroke_width=7), Line([.3, -.9, 0], [0, -.35, 0], color=GREY_A, stroke_width=7), dish).scale(k, about_point=[0, -.9, 0]).shift(np.array([at[0], at[1] + .9, 0]))

    # ============================================================ opening
    def p_open_1(self, t):
        o = np.array([-3.0, -4.3, 0])
        self.show([FadeIn(self.horizon(o, 3.0, View(-60, 35)))], rt=.5)
        a = ValueTracker(0)
        c = np.array([-3.0, .3, 0])
        s1 = always_redraw(lambda: sat(c + (1 - a.get_value()) * np.array([-3.2, 1.0, 0]), 1.5, -.3))
        s2 = always_redraw(lambda: sat(c + (1 - a.get_value()) * np.array([2.9, 1.5, 0]), 1.5, .45))
        self.add(s1, s2)
        t.at("two satellites crashed", a.animate(rate_func=linear).set_value(1), rt=2.0)
        self.stop(s1)
        self.stop(s2)
        self.play(FadeIn(Star(9, outer_radius=.9, inner_radius=.45, color=RED, fill_color=VEC, fill_opacity=1).move_to(c)), run_time=.3)
        t.at("Iridium thirty three", FadeIn(T("Iridium 33", 3.7, 1.5, 46)))
        t.at("Cosmos twenty two fifty one", FadeIn(T("Cosmos 2251", 3.7, .7, 46)))
        t.at("the first time", FadeIn(T("the first recorded crash", 3.7, -.6, 38, RED)))

    def horizon(self, o, R, v):
        """A globe that the lower edge of the picture cuts, on purpose."""
        g = self.globe(o, R, v, 0, land=True)
        for m in g.get_family():
            m.audit_ok = True
        return g

    def swarm(self, n=130, o=(0, -.4), R=1.25):
        g = np.random.default_rng(4)
        o = np.array([o[0], o[1], 0.0])
        m = VGroup()
        while len(m) < n:
            q = np.array([g.uniform(-2.9, 2.9), g.uniform(-2.3, 2.3), 0])
            if np.linalg.norm(q) > R * 1.08 and np.linalg.norm(q) < R * 1.08 + abs(g.normal(0, .75)):
                m.add(Dot(o + q, radius=.045, color=GREY_A))
        m.audit_ok = True
        return m

    def p_open_2(self, t):
        o = (-2.8, -.4)
        self.show([FadeIn(self.globe(o, 1.25, View(0, 25), 0, land=True))], rt=.5)
        t.at("one satellite", FadeIn(Dot([-1.3, .65, 0], radius=.13, color=VC)), FadeIn(T("yours", 3.8, 1.9, 40, VC)))
        t.at("thousands of others", LaggedStart(*[FadeIn(d) for d in self.swarm(o=o)], lag_ratio=.01), FadeIn(T("thousands of others", 3.8, .9, 40, GREY_A)), rt=1.8)
        t.at("comes too close", FadeIn(T("Who comes too close?", 3.7, -.6, 36, RED)))

    def p_open_3(self, t):
        self.show([HD("Who tells you where they are?")], rt=.4)
        t.at("A broken piece", FadeIn(Polygon([-5.0, 1.4, 0], [-3.9, 1.1, 0], [-3.7, .2, 0], [-4.5, .5, 0], [-5.2, .1, 0], color=GREY_B, fill_color=GREY_D, fill_opacity=1)), FadeIn(T("no answer", -1.6, .8, 46, RED)))
        t.at("two lines of text", FadeIn(self.tle(y=(-1.2, -1.85))))

    def p_open_4(self, t):
        self.show([HD("the European Space Agency")], rt=.4)
        t.at("two of its satellites", FadeIn(sat([-4.4, .3, 0], 2.6)), FadeIn(sat([-1.6, .3, 0], 2.6)))
        t.at("E R S two", FadeIn(T("ERS-2", -4.4, -.8, 44, VC)))
        t.at("Envisat", FadeIn(T("Envisat", -1.6, -.8, 44, VC)))
        t.at("for a first look", FadeIn(T("two lines per object:", 3.7, .5, 38)), FadeIn(T("a first look", 3.7, -.3, 46, VEC)))

    def p_open_5(self, t):
        self.show([FadeIn(self.tle(y=(1.7, 1.05)))], rt=.5)
        self.rows(t, (("What's written", "What do they say?", WHITE), ("How do you turn them", "How do they become a place?", WHITE), ("how far can you trust", "How far can you trust it?", VEC)), y=-.2, dy=1.05, size=46)

    def p_open_6(self, t):
        self.show([HD("from before")], rt=.4)
        t.at("The six orbital elements", FadeIn(T("six elements", -4.3, 1.2, 40, VEC)), FadeIn(tex(r"a,\ e,\ i,\ \Omega,\ \omega,\ M", size=58).move_to([-4.0, .3, 0])))
        t.at("the angle of the Earth", FadeIn(T("the angle of the Earth", 3.6, 1.2, 40, THC)), FadeIn(tex(r"\theta", size=80, color=THC).move_to([3.6, .3, 0])))
        t.at("the two forces", FadeIn(T("the belt", -4.0, -1.6, 44, BELT)), FadeIn(T("the air", 3.6, -1.6, 44, SKY)))

    def p_open_7(self, t):
        self.goals(t, ["read the two lines and check them", "turn them into a position, with an honest error", "say where the satellite passes, and how high"], ["Read the two lines", "Turn them into", "And say where"], "after this lecture, you can", 40)

    # ============================================================ 1 punch cards
    def p_card_1(self, t):
        self.show([FadeIn(self.tle(y=(.9, .1)))], rt=.5)
        t.at("International Space Station", FadeIn(T("International Space Station", 0, -1.3, 46, VC)))
        t.at("one day in December", FadeIn(T("December 2019", 0, -2.1, 40)), FadeIn(T("example set of the sgp4 library documentation", 0, -2.85, 30, GREY_B)))

    def p_card_2(self, t):
        self.show([FadeIn(self.tle(y=(1.4, .75)))], rt=.4)
        t.at("a two line element set", FadeIn(T("two-line element set", 0, -.6, 52)))
        t.at("People just say", FadeIn(T("TLE", 0, -1.9, 84, VEC)))

    def p_card_3(self, t):
        g, ar = self.flow([("sensors", "watch"), ("Space", "Force"), ("public", "website")], .3, [GREY_A, WHITE, VEC], 3.2, 38)
        self.show([HD("Where do they come from?")], rt=.3)
        t.at("the United States Space Force", FadeIn(g[1]))
        t.at("with its sensors", FadeIn(g[0]), FadeIn(ar[0]))
        t.at("on a public website", FadeIn(g[2]), FadeIn(ar[1]))

    def p_card_4(self, t):
        self.show([FadeIn(self.tle(y=(1.5, .85)))], rt=.4)
        self.rows(t, (("There are no names", "no names", RED), ("no units", "no units", RED), ("not even a decimal point", "missing decimal points", RED)), y=-.3, dy=.95, size=46)

    def punch(self, s=L1, o=(0, -.35), w=12.4, h=4.4):
        """A punch card with one hole pattern per column (a sketch of the principle)."""
        o = np.array([o[0], o[1], 0.0])
        a, b = o + [-w / 2, h / 2, 0], o + [w / 2, -h / 2, 0]
        g = VGroup(Polygon(a + [.5, 0, 0], [b[0], a[1], 0], b, [a[0], b[1], 0], a + [0, -.5, 0], color=GREY_A, fill_color="#d9cba3", fill_opacity=1, stroke_width=4))
        x = lambda c: a[0] + .45 + c * (w - .9) / 79
        for c in range(80):
            for r in range(10):
                d = c < len(s) and s[c].isdigit() and int(s[c]) == r
                g.add(Rectangle(width=.085, height=.22, color="#1b1b1b" if d else "#bfae80", fill_color="#1b1b1b", fill_opacity=1 if d else 0, stroke_width=0 if d else 1).move_to([x(c), a[1] - .95 - r * .345, 0]))
        g.add(Text(s, font=MONO, font_size=23, color="#1b1b1b").set(width=x(68) - x(0) + .1).move_to([(x(0) + x(68)) / 2, a[1] - .4, 0]))
        g.audit_ok = True
        for m in g:
            m.audit_ok = True
        return g

    def p_card_5(self, t):
        self.show([HD("history")], rt=.4)
        t.at("the time of punch cards", FadeIn(self.punch()), rt=1.0)
        t.at("each letter had its own column", FadeIn(T("one letter = one column", 0, -2.95, 42, VEC)))

    def p_card_6(self, t):
        self.show([FadeIn(self.tle(y=(1.3, .65)))], rt=.4)
        t.at("sixty nine characters", FadeIn(self.span([-6.55, 0, 0], [6.55, 0, 0], VEC)), FadeIn(T("69 characters", 0, -.5, 46, VEC)))
        t.at("people left out everything", FadeIn(T("leave out what the reader knows", 0, -1.9, 46)))

    def p_card_7(self, t):
        self.show([FadeIn(self.tle([(2, 9, 16, VEC)], y=(1.45, .8)))], rt=.4)
        t.at("You count columns", FadeIn(T("count columns", 0, -.4, 56, VEC)))
        t.at("The inclination is in", FadeIn(T("inclination: line 2, columns 9–16", 0, -1.7, 44)))

    def p_card_8(self, t):
        self.show([HD("copied from an email")], rt=.4)
        a, b = L2[:25], L2[:25].replace("  ", " ", 1)
        x = -5.4
        A = Text(a, font=MONO, font_size=48).move_to([x, .7, 0], aligned_edge=LEFT)
        w = (A[-1].get_x() - A[0].get_x()) / 24
        x0 = A[0].get_x()
        box = lambda y, c: Rectangle(width=8 * w + .1, height=.85, color=c, stroke_width=5).move_to([x0 + 20.5 * w, y, 0])
        t.at("You copy the lines", FadeIn(A), FadeIn(box(.7, GREEN)), FadeIn(T("columns 18–25", x0 + 20.5 * w, 1.5, 32, GREEN)))
        t.at("two spaces into one", FadeIn(Text(b, font=MONO, font_size=48).move_to([x, -.7, 0], aligned_edge=LEFT)))
        r = box(-.7, RED)
        t.at("moved by one column", FadeIn(r))
        t.at("at eleven degrees", FadeIn(T(f"node: {b[17:25].strip()}°, not {a[17:25]}°", 0, -2.2, 44, RED)))
        assert a[17:25] == "211.2001" and b[17:25].strip() == "11.2001"

    def p_card_9(self, t):
        self.show([FadeIn(self.tle([(1, 1, 1, SKY), (2, 1, 1, SKY)]))], rt=.5)
        t.at("the number of the object", FadeIn(self.tle([(1, 3, 7, VEC), (2, 3, 7, VEC)])), FadeIn(self.big("25544", -3.2, -.8, 70)), FadeIn(T("catalogue number", 3.0, -.8, 44)))
        t.at("the same in both lines", FadeIn(T("the same in both lines", 0, -2.2, 42, GREEN)))

    def p_card_10(self, t):
        self.show([FadeIn(self.tle([(1, 10, 15, VEC)]))], rt=.5)
        t.at("Ninety eight", FadeIn(self.big("98 067 A", 0, -.5, 70)))
        t.at("the year nineteen ninety eight", FadeIn(T("year 1998", -3.8, -1.8, 42)))
        t.at("launch number sixty seven", FadeIn(T("launch 67", 0, -1.8, 42)))
        t.at("piece A", FadeIn(T("piece A", 3.8, -1.8, 42)))

    def p_card_11(self, t):
        self.show([HD("five places for the number")], rt=.4)
        t.at("only five places", FadeIn(VGroup(*[Square(1.1, color=VEC, stroke_width=5).move_to([1.35 * (k - 2), .9, 0]) for k in range(5)])))
        t.at("the numbers are running out", FadeIn(T("99999 is the last one", 0, -.6, 46, RED)))
        t.at("the content is the same", FadeIn(T("new format, same content", 0, -1.9, 46, GREEN)))

    def p_card_12(self, t):
        self.show([FadeIn(self.tle())], rt=.5)
        self.rows(t, (("one object in two lines", "one object, two lines, 69 characters", WHITE), ("The meaning of a digit", "the column gives the meaning", VEC), ("never split the line", "never split at the spaces", RED)), y=-.35, dy=.95, size=44)

    # ============================================================ 2 line two
    def p_orbit_1(self, t):
        self.show([FadeIn(self.tle([(2, 9, 63, VEC)]))], rt=.5)
        t.at("This is the orbit", FadeIn(T("line 2 is the orbit", 0, -.6, 56, VEC)))
        t.at("you already know", FadeIn(tex(r"i\quad \Omega\quad e\quad \omega\quad M\quad n", size=70).move_to([0, -1.9, 0])))

    def tilted(self, extra=True, o=(3.6, -1.25), R=.85):
        """The Earth with the orbit of the station."""
        v = View(-20, 18).at((*o, 0), R)
        orb = InSpace(Conic.radii(RE + 1500, RE + 1500), 51.6, 0)
        P = orb.curve()
        g = VGroup(self.globe(o, R, v, 0, land=True), self.space_path(v, P, VC, 6))
        return g, v, orb

    def p_orbit_2(self, t):
        self.show([FadeIn(self.tle([(2, 9, 16, VEC)]))], rt=.5)
        t.at("fifty one point six degrees", FadeIn(self.big("51.6439", -3.4, -.7, 62)), FadeIn(tex(r"i = 51.6^\circ", size=64).move_to([-3.4, -2.0, 0])))
        g, v, orb = self.tilted()
        t.at("tilted against the equator", FadeIn(g), FadeIn(self.fan3(v, orb.E, np.array([0, 0, 1.0]), 51.6 * D, 1.5, VEC, 8)), FadeIn(self.ray(v, orb.E, 1.0, 1.6, GREY_A, 5)))

    def p_orbit_3(self, t):
        self.show([FadeIn(self.tle([(2, 18, 25, VEC)]))], rt=.5)
        t.at("two hundred and eleven degrees", FadeIn(self.big("211.2001", -3.4, -.7, 62)), FadeIn(tex(r"\Omega = 211.2^\circ", size=64).move_to([-3.4, -2.0, 0])))
        v = View(60, 28).at((3.6, -1.25, 0), .85)
        orb = InSpace(Conic.radii(RE + 1500, RE + 1500), 51.6, 211.2)
        X = np.array([1.0, 0, 0])
        t.at("crosses the equator", FadeIn(self.globe((3.6, -1.25), .85, v, 0, land=False)), FadeIn(self.space_path(v, orb.curve(), VC, 6)), FadeIn(self.ray(v, X, 1.0, 1.75, GREY_A, 6)),
             FadeIn(self.fan3(v, X, np.array([0, 1.0, 0]), 211.2 * D, 1.5, VEC, 7)), FadeIn(Dot(v.p(orb.N * orb.orb.rp / RE), radius=.12, color=VEC)))

    def p_orbit_4(self, t):
        self.show([FadeIn(self.tle([(2, 27, 33, VEC)]))], rt=.5)
        t.at("zero, zero, zero", FadeIn(self.big("0007417", 0, -.6, 72)))
        t.at("Can an ellipse", FadeIn(T("e = 7417 ?", 0, -2.0, 52, RED)))

    def p_orbit_5(self, t):
        self.show([FadeIn(self.tle([(2, 27, 33, VEC)]))], rt=.5)
        t.at("it's always below one", FadeIn(self.big("0007417", -3.4, -.6, 58)), FadeIn(tex(r"e < 1", size=64).move_to([-3.4, -1.9, 0])))
        t.at("put them back in front", FadeIn(self.big("0.0007417", 3.4, -.6, 58, GREEN)), FadeIn(arrow2([-1.4, -.6, 0], [.6, -.6, 0], WHITE)))
        t.at("almost a circle", FadeIn(T("almost a circle", 3.4, -1.9, 44)))

    def p_orbit_6(self, t):
        self.show([FadeIn(self.tle([(2, 35, 42, VEC), (2, 44, 51, SKY)]))], rt=.5)
        t.at("the argument of perigee", FadeIn(tex(r"\omega = 17.7^\circ", size=62, color=VEC).move_to([-3.4, -.6, 0])), FadeIn(T("lowest point", -3.4, -1.5, 40)))
        t.at("the mean anomaly", FadeIn(tex(r"M = 85.6^\circ", size=62, color=SKY).move_to([3.4, -.6, 0])), FadeIn(T("the steady clock hand", 3.4, -1.5, 40)))

    def p_orbit_7(self, t):
        self.show([FadeIn(self.tle([(2, 9, 51, GREEN)]))], rt=.4)
        t.at("five numbers", FadeIn(tex(r"i\quad \Omega\quad e\quad \omega\quad M", size=76, color=GREEN).move_to([-1.2, -.7, 0])))
        t.at("One is missing", FadeIn(tex(r"\text{?}", size=100, color=RED).move_to([3.9, -.7, 0])), rt=.5)

    def p_orbit_8(self, t):
        self.show([FadeIn(self.tle([(2, 53, 63, VEC)]))], rt=.4)
        t.at("the mean motion", FadeIn(self.big("15.50103472", -3.0, -.7, 56)), FadeIn(T("mean motion n", 3.6, -.7, 44)))
        t.at("the number of turns", FadeIn(T("turns per day", 3.6, -1.6, 44, VEC)))

    def p_orbit_9(self, t):
        self.show([HD("Why turns, and not kilometres?")], rt=.4)
        t.at("with a ruler", FadeIn(T("size: no ruler up there", 0, 1.1, 46, RED)))
        t.at("count turns for days", FadeIn(T("turns: count them for days", 0, 0, 46, GREEN)))
        t.at("Kepler's third law", FadeIn(T("Kepler's third law:  n  ↔  a", 0, -1.3, 46, VEC)))

    def p_orbit_10(self, t):
        self.show([HD("Can it be right?")], rt=.4)
        t.at("one thousand four hundred and forty", FadeIn(tex(r"\frac{1440\ \text{min}}{15.5}", size=90).move_to([-2.6, .1, 0])))
        t.at("about ninety three minutes", FadeIn(tex(r"\approx 93\ \text{min}", size=84, color=VEC).move_to([2.4, .1, 0])))
        t.at("a low orbit", FadeIn(T("a low orbit", 0, -1.9, 46, GREEN)))

    def p_orbit_11(self, t):
        self.show([HD("How sharp is the format?")], rt=.4)
        t.at("The last digit of an angle", FadeIn(self.big("51.643", -3.8, .7, 70, WHITE)), FadeIn(self.big("9", -1.72, .7, 70)))
        t.at("one ten thousandth of a degree", FadeIn(tex(r"0.0001^\circ", size=70, color=VEC).move_to([2.6, .7, 0])))
        t.at("about twelve metres", FadeIn(T("at the station: 12 m", 0, -1.0, 56, VEC)))

    def p_orbit_12(self, t):
        self.show([FadeIn(self.tle([(2, 9, 63, VEC)]))], rt=.5)
        t.at("Three angles", FadeIn(tex(r"i,\ \Omega,\ \omega", size=64).move_to([-4.6, -.6, 0])), FadeIn(T("direction", -4.6, -1.5, 36, GREY_A)))
        t.at("the eccentricity with", FadeIn(tex(r"e = 0.\ldots", size=64).move_to([-1.4, -.6, 0])), FadeIn(T("hidden point", -1.4, -1.5, 36, GREY_A)))
        t.at("the mean anomaly", FadeIn(tex(r"M", size=64).move_to([1.6, -.6, 0])), FadeIn(T("place", 1.6, -1.5, 36, GREY_A)))
        t.at("the turns per day", FadeIn(tex(r"n", size=64).move_to([4.6, -.6, 0])), FadeIn(T("size", 4.6, -1.5, 36, GREY_A)))

    # ============================================================ 3 time, drag, check
    def p_time_1(self, t):
        self.show([HD("six numbers"), FadeIn(tex(r"i\quad \Omega\quad e\quad \omega\quad M\quad n", size=72, color=GREEN).move_to([0, 1.0, 0]))], rt=.4)
        t.at("more than seven kilometres", FadeIn(T("7.7 km in every second", 0, -.5, 50, VC)))
        t.at("what else must you know", FadeIn(T("What is missing?", 0, -1.9, 50, VEC)))

    def p_time_2(self, t):
        self.show([FadeIn(self.tle([(1, 19, 32, VEC)]))], rt=.4)
        t.at("the epoch", FadeIn(self.big("19343.69339541", -2.8, -.7, 50)), FadeIn(T("the epoch", 3.8, -.7, 50, VEC)))
        t.at("in U T C", FadeIn(T("in UTC", 3.8, -1.7, 44)))

    def p_time_3(self, t):
        self.show([FadeIn(self.tle([(1, 19, 20, VEC)]))], rt=.4)
        t.at("The first two digits", FadeIn(self.big("19", -3.6, -.9, 90)), FadeIn(T("year", -3.6, -2.1, 40)))
        t.at("From fifty seven", FadeIn(T("57–99:  19..", 2.8, -.5, 48)))
        t.at("From zero to", FadeIn(T("00–56:  20..", 2.8, -1.6, 48)))

    def p_time_4(self, t):
        self.show([HD("the first satellite")], rt=.4)
        c = np.array([-3.2, 0, 0])
        t.at("Because Sputnik", FadeIn(VGroup(*[Line(c, c + [2.4 * np.cos(q), 2.4 * np.sin(q), 0], color=GREY_A, stroke_width=5) for q in (2.55, 2.85, 3.43, 3.73)], Circle(.62, color=GREY_A, fill_color=GREY_B, fill_opacity=1, stroke_width=4).move_to(c))), FadeIn(T("Sputnik, 1957", 3.2, .8, 50, VEC)))
        t.at("the year twenty nineteen", FadeIn(T("19  →  2019", 3.2, -.9, 54, GREEN)))

    def p_time_5(self, t):
        self.show([FadeIn(self.tle([(1, 21, 32, VEC)]))], rt=.4)
        t.at("Day three hundred and forty three", FadeIn(self.big("343", -4.4, -.6, 66)), FadeIn(T("9 December", -4.4, -1.7, 42)))
        t.at("point six nine of a day", FadeIn(self.big(".69339541", .4, -.6, 54, SKY)), FadeIn(T("part of the day", .4, -1.7, 42, SKY)))
        t.at("sixteen thirty eight", FadeIn(T("16:38 UTC", 4.8, -.6, 46, GREEN)))

    def p_time_6(self, t):
        self.show([HD("a trap: the count begins with one")], rt=.4)
        a, b = [-5.4, 0, 0], [5.4, 0, 0]
        ln = VGroup(Line(a, b, color=GREY_B, stroke_width=6), *[Line([x, -.2, 0], [x, .2, 0], color=GREY_B, stroke_width=6) for x in (-5.4, -1.8, 1.8, 5.4)])
        t.at("Day one point zero", FadeIn(ln), FadeIn(T("1.0", -5.4, .7, 48, VEC)), FadeIn(T("2.0", -1.8, .7, 48)), FadeIn(T("3.0", 1.8, .7, 48)), FadeIn(T("4.0", 5.4, .7, 48)), FadeIn(T("1 Jan, 0 h", -5.2, -.7, 38, VEC)))
        t.at("take one day away", FadeIn(T("time since New Year = day − 1", 0, -1.9, 50, GREEN)))

    def p_time_7(self, t):
        self.show([FadeIn(self.tle([(1, 54, 61, SKY)]))], rt=.4)
        t.at("It's called B star", FadeIn(tex(r"B^*", size=100, color=SKY).move_to([-4.8, -.9, 0])))
        t.at("A large B meant", FadeIn(tex(r"\text{large } B\text{:}", size=56).move_to([-1.0, -.6, 0])), FadeIn(T("little drag", 3.0, -.6, 44, GREEN)))
        t.at("A large B star means", FadeIn(tex(r"\text{large } B^*\text{:}", size=56).move_to([-1.0, -1.8, 0])), FadeIn(T("a lot of drag", 3.0, -1.8, 44, RED)))

    def p_time_8(self, t):
        self.show([FadeIn(self.tle([(1, 54, 61, SKY)]))], rt=.4)
        t.at("Three eight seven nine two", FadeIn(self.big("38792-4", -3.6, -.6, 64, SKY)))
        t.at("The hidden point", FadeIn(tex(r"0.38792", size=70, color=SKY).move_to([1.4, -.6, 0])), FadeIn(arrow2([-1.6, -.6, 0], [-.3, -.6, 0], WHITE)))
        t.at("a power of ten", FadeIn(tex(r"\times 10^{-4}", size=70, color=VEC).move_to([4.4, -.52, 0])))
        t.at("for each radius of the Earth", FadeIn(T("per Earth radius", 2.9, -1.8, 42)))

    def p_time_9(self, t):
        self.show([HD("a strange case")], rt=.4)
        t.at("the B star is negative", FadeIn(tex(r"B^* < 0", size=110, color=RED).move_to([0, .8, 0])))
        t.at("pushes the satellite forward", FadeIn(T("Does the air push it forward?", 0, -1.2, 48)))

    def p_time_10(self, t):
        g, ar = self.flow([("obser-", "vations"), ("fit",), ("orbit", "and B*")], 1.0, [GREY_A, WHITE, SKY], 3.2, 38)
        self.show([], rt=.3)
        t.at("a free number in a calculation", FadeIn(g[1]), FadeIn(g[2]), FadeIn(ar[1]))
        t.at("fits to the observations", FadeIn(g[0]), FadeIn(ar[0]))
        t.at("the light of the Sun", FadeIn(T("sunlight", -3.2, -1.2, 44, GOLD_)))
        t.at("a small push from an engine", FadeIn(T("engine", 3.2, -1.2, 44, RED)))
        t.at("even become negative", FadeIn(T("all of it ends up in B*", 0, -2.3, 44, SKY)))

    def p_time_11(self, t):
        self.show([FadeIn(self.tle([(1, 69, 69, VEC), (2, 69, 69, VEC)]))], rt=.4)
        self.rows(t, (("You add up all the digits", "add up the digits before it", WHITE), ("each minus sign", "each minus sign counts as 1", WHITE), ("the last digit", "keep the last digit of the sum", VEC)), y=-.35, dy=.95, size=44)

    def p_time_12(self, t):
        self.show([HD("What does the check see?")], rt=.4)
        t.at("one digit was read wrong", FadeIn(self.big("51.6439", -4.3, 1.0, 50, WHITE)), FadeIn(arrow2([-2.5, 1.0, 0], [-1.4, 1.0, 0], WHITE)), FadeIn(self.big("51.6489", .5, 1.0, 50, WHITE)), FadeIn(T("found", 4.4, 1.0, 46, GREEN)))
        t.at("two digits have changed places", FadeIn(self.big("51.6439", -4.3, -.4, 50, WHITE)), FadeIn(arrow2([-2.5, -.4, 0], [-1.4, -.4, 0], WHITE)), FadeIn(self.big("51.6349", .5, -.4, 50, WHITE)), FadeIn(T("not found", 4.4, -.4, 46, RED)))
        t.at("not a proof", FadeIn(T("a good sign, not a proof", 0, -2.0, 46, VEC)))

    def p_time_13(self, t):
        self.show([FadeIn(self.tle([(1, 19, 32, VEC), (1, 54, 61, SKY), (1, 69, 69, GREEN)]))], rt=.5)
        self.rows(t, (("gives you the epoch", "epoch: year and day, from 1.0", VEC), ("a number for the drag", "B*: drag, and hidden errors", SKY), ("the last digit", "last digit: a check", GREEN)), y=-.35, dy=.95, size=44)

    # ============================================================ 4 mean elements
    def p_mean_1(self, t):
        g, ar = self.flow([("six", "elements"), ("your", "program"), ("$\\mathbf r, \\mathbf v",)], .5, [GREEN, WHITE, VC], 3.2, 40)
        self.show([HD("Let's try it")], rt=.3)
        t.at("six elements and a time", FadeIn(g[0]))
        t.at("you have a program", FadeIn(g[1]), FadeIn(ar[0]))
        t.at("put them in and look", FadeIn(g[2]), FadeIn(ar[1]), FadeIn(T("from Module 3", 0, -1.0, 36, GREY_B)))

    def p_mean_2(self, t):
        k = .42
        c = np.array([-3.6, -1.7, 0])
        p = c + k * np.array([OFF_I, OFF_R, 0])
        self.show([HD("at the epoch")], rt=.4)
        t.at("You get a position", FadeIn(Dot(p, radius=.14, color=RED)), FadeIn(T("your program", p[0] + 1.9, p[1], 36, RED)))
        t.at("the right answer", FadeIn(Dot(c, radius=.14, color=GREEN)), FadeIn(T("right", c[0] + 1.0, c[1], 36, GREEN)))
        t.at("more than seven and a half", FadeIn(Line(c, p, color=VEC, stroke_width=7)), FadeIn(T(f"{OFF:.1f} km", 3.8, .3, 70, VEC)))
        t.at("at the very first moment", FadeIn(T("after 0 seconds", 3.8, -.9, 42)))

    def p_mean_3(self, t):
        self.show([HD("How can that be?")], rt=.3)
        t.at("read every digit correctly", FadeIn(T("every digit is right", 0, 1.0, 48, GREEN)))
        t.at("about twelve metres", FadeIn(T("format: 12 m", -3.2, -.7, 50)), FadeIn(T(f"error: {OFF:.1f} km", 3.2, -.7, 50, RED)))

    def sea(self, f=0.0, o=-.6):
        x = np.linspace(-7.1, 7.1, 200)
        y = o + .45 * np.sin(1.7 * x + f) + .16 * np.sin(4.1 * x + 1.7 * f)
        m = Polygon(*[[a, b, 0] for a, b in zip(x, y)], [7.1, -3.9, 0], [-7.1, -3.9, 0], color=SKY, fill_color="#1d4d7a", fill_opacity=.85, stroke_width=4)
        m.audit_ok = True
        return m

    def p_mean_4(self, t):
        f = ValueTracker(0)
        w = always_redraw(lambda: self.sea(f.get_value()))
        self.show([FadeIn(w)], rt=.5)
        self.add(w)
        t.at("how high it is right now", f.animate(rate_func=linear).set_value(5), FadeIn(T("right now: with this wave", -3.3, 1.5, 38, VC)), rt=2.4)
        ln = Line([-7.1, -.6, 0], [7.1, -.6, 0], color=VEC, stroke_width=7)
        ln.audit_ok = True
        t.at("on average", FadeIn(ln), FadeIn(T("on average", 4.0, 1.5, 42, VEC)), rt=.7)
        self.stop(w)

    def osc_chart(self, o=(-5.4, -2.5), w=7.4, h=4.4):
        ax, P = self.chart(o, w, h, (0, 3), (-8, 8), None, "size of the orbit", 32)
        for x in (1, 2, 3):
            ax.add(txt(str(x), 30, GREY_B).move_to(P(x, -8) + .32 * DOWN))
        ax.add(txt("turns", 30, GREY_B).move_to(P(3, -8) + [.9, -.32, 0]))
        return ax, P, self.curve(P, TS_ / 5570.14, OSC, VC, 6)

    def p_mean_5(self, t):
        ax, P, c = self.osc_chart()
        self.show([FadeIn(ax)], rt=.5)
        t.at("goes up and down", Create(c), rt=2)
        t.at("the swing for our", FadeIn(T("the station", 4.7, 1.4, 42, VC)))
        t.at("twelve kilometres", FadeIn(self.span(P(2.98, OSC.min()) + .3 * RIGHT, P(2.98, OSC.max()) + .3 * RIGHT, VEC)), FadeIn(T("12 km", 4.7, -.3, 56, VEC)))

    def p_mean_6(self, t):
        ax, P, c = self.osc_chart()
        self.show([FadeIn(ax), FadeIn(c)], rt=.5)
        t.at("is called osculating", FadeIn(T("osculating", 4.8, 1.2, 46, VC)), FadeIn(T("this moment", 4.8, .5, 34, GREY_A)))
        ln = Line(P(0, 0), P(3, 0), color=VEC, stroke_width=7)
        t.at("is called mean", FadeIn(ln), FadeIn(T("mean", 4.8, -.7, 46, VEC)), FadeIn(T("without waves", 4.8, -1.4, 34, GREY_A)))

    def p_mean_7(self, t):
        self.show([FadeIn(self.tle([(2, 9, 63, VEC)]))], rt=.4)
        t.at("all the values are mean values", FadeIn(T("all of them: mean values", 0, -.7, 54, VEC)))
        t.at("Nobody writes it", FadeIn(T("not written anywhere on the lines", 0, -2.0, 42, RED)))

    def p_mean_8(self, t):
        self.show([FadeIn(self.sea(2.0))], rt=.4)
        ln = Line([-7.1, -.6, 0], [7.1, -.6, 0], color=VEC, stroke_width=7)
        ln.audit_ok = True
        t.at("the calm sea level", FadeIn(ln), FadeIn(T("the TLE gives this", -3.6, 1.7, 40, VEC)))
        t.at("the water of this moment", FadeIn(T("your program wants this", 3.4, 1.7, 40, VC)))

    def p_mean_9(self, t):
        self.show([HD("averages?")], rt=.4)
        t.at("publish averages", FadeIn(T("average", -3.4, .3, 60, VEC)))
        t.at("the real position", FadeIn(T("or the real position?", 3.0, .3, 48, VC)))

    def p_mean_10(self, t):
        ax, P, c = self.osc_chart()
        ln = Line(P(0, 0), P(3, 0), color=VEC, stroke_width=7)
        self.show([FadeIn(ax)], rt=.4)
        t.at("A mean orbit is simple", FadeIn(ln), FadeIn(T("mean: simple", 4.7, .9, 42, VEC)))
        t.at("with a short formula", FadeIn(T("a short formula", 4.7, .2, 36)))
        t.at("shake up and down", Create(c), FadeIn(T("real: all forces", 4.7, -1.1, 42, VC)))
        t.at("a big program", FadeIn(T("a big program", 4.7, -1.8, 36)))

    def p_mean_11(self, t):
        ax, P, c = self.osc_chart()
        self.show([FadeIn(ax), FadeIn(c.set_stroke(opacity=.5))], rt=.4)
        t.at("not only one way", FadeIn(Line(P(0, 0), P(3, 0), color=VEC, stroke_width=7)), FadeIn(T("average 1", 4.7, .9, 42, VEC)))
        t.at("leaves out its own waves", FadeIn(Line(P(0, 1.6), P(3, 1.6), color=RED, stroke_width=7)), FadeIn(T("average 2", 4.7, .1, 42, RED)))
        t.at("don't fit to another one", FadeIn(T("(sketch)", 4.6, -1.2, 34, GREY_A)))

    def lock(self, x, y, c):
        return VGroup(Arc(.42, 0, PI, color=c, stroke_width=12).move_to([x, y + .62, 0]), RoundedRectangle(width=1.4, height=1.1, corner_radius=.12, color=c, fill_color=c, fill_opacity=.35, stroke_width=6).move_to([x, y - .1, 0]), Dot([x, y - .05, 0], radius=.13, color=WHITE))

    def key(self, x, y, c):
        return VGroup(Circle(.36, color=c, stroke_width=11).move_to([x - .7, y, 0]), Line([x - .34, y, 0], [x + .9, y, 0], color=c, stroke_width=11), Line([x + .55, y, 0], [x + .55, y - .3, 0], color=c, stroke_width=11), Line([x + .85, y, 0], [x + .85, y - .35, 0], color=c, stroke_width=11))

    def p_mean_12(self, t):
        self.show([], rt=.2)
        t.at("a theory called S G P four", FadeIn(self.key(-4.6, .9, VEC)), FadeIn(T("TLE", -4.6, .1, 48, VEC)), FadeIn(self.lock(-.2, .8, GREEN)), FadeIn(T("SGP4", -.2, -.3, 48, GREEN)))
        t.at("like a key belongs", FadeIn(arrow2([-3.4, .9, 0], [-1.3, .9, 0], WHITE)), FadeIn(T("fits", -2.4, 1.5, 40, GREEN)))
        t.at("With any other program", FadeIn(self.lock(4.4, .8, RED)), FadeIn(T("others", 4.4, -.3, 48, RED)))
        t.at("wrong at the start", FadeIn(T(f"others: wrong from the start", 0, -1.8, 46, RED)))

    def p_mean_13(self, t):
        self.show([FadeIn(self.tle([(2, 9, 63, VEC)]))], rt=.4)
        self.rows(t, (("are mean values", "mean values, not the moment", VEC), ("Never put them", "never into your own propagator", RED), ("Give them to", "give them to SGP4", GREEN)), y=-.35, dy=.95, size=46)

    # ============================================================ 5 what SGP4 does
    def p_engine_1(self, t):
        self.show([FadeIn(T("SGP4", 0, 1.5, 84, GREEN))], rt=.4)
        t.at("simplified general perturbations", FadeIn(T("simplified general perturbations 4", 0, .3, 46)))
        t.at("the nineteen seventies", FadeIn(T("from the 1970s", 0, -.9, 44, VEC)))
        t.at("use it every day", FadeIn(T("still in use every day", 0, -1.8, 44)))

    def p_engine_2(self, t):
        self.show([HD("lecture 1: many small steps")], rt=.4)
        x = np.linspace(-5.6, 5.6, 29)
        y = .2 + .5 * np.sin(x)
        P = [np.array([a, b, 0]) for a, b in zip(x, y)]
        t.at("we made many small steps", LaggedStart(*[FadeIn(VGroup(Line(a, b, color=GREY_B, stroke_width=5), Dot(b, radius=.07, color=VC))) for a, b in zip(P, P[1:])], lag_ratio=.06), rt=2.2)
        t.at("between now and tomorrow", FadeIn(T("now", -5.6, -1.0, 40)), FadeIn(T("tomorrow", 5.3, -1.0, 40)))
        t.at("it takes time", FadeIn(T("precise, but slow", 0, -2.1, 46, VEC)))

    def p_engine_3(self, t):
        g, ar = self.flow([("mean", "elements"), ("move", "them on"), ("add the", "waves"), ("$\\mathbf r, \\mathbf v",)], .6, [VEC, WHITE, SKY, VC], 2.35, 34)
        self.show([HD("a formula, no steps")], rt=.4)
        t.at("You put in a time", FadeIn(g[0]))
        t.at("moves the mean elements forward", FadeIn(g[1]), FadeIn(ar[0]))
        t.at("The node turns", FadeIn(T("node, perigee, air", -1.9, -.9, 36)))
        t.at("puts the waves back on", FadeIn(g[2]), FadeIn(ar[1]))
        t.at("a position and a velocity", FadeIn(g[3]), FadeIn(ar[2]))

    def p_engine_4(self, t):
        x = np.linspace(-5.6, 5.6, 120)
        ln = VMobject(color=GREY_D, stroke_width=5).set_points_as_corners([[a, .3 + .5 * np.sin(a), 0] for a in x])
        self.show([HD("one jump"), FadeIn(ln), FadeIn(Dot([-5.6, .3 + .5 * np.sin(-5.6), 0], radius=.12, color=VC)), FadeIn(T("now", -5.6, -.6, 40))], rt=.4)
        t.at("next Tuesday at noon", FadeIn(CurvedArrow([-5.4, .8, 0], [4.4, .1, 0], angle=-.7, color=VEC, stroke_width=7)), FadeIn(Dot([4.6, .3 + .5 * np.sin(4.6), 0], radius=.12, color=VC)), FadeIn(T("Tuesday, noon", 4.4, -1.0, 40)))
        t.at("one million positions", FadeIn(T("1 000 000 positions: under one second", 0, -2.2, 44, VEC)))

    def p_engine_5(self, t):
        self.show([HD("the price")], rt=.4)
        t.at("Simplified means simplified", FadeIn(self.fat((-3.8, -.3), 1.25)))
        t.at("the belt of the Earth", FadeIn(T("a few simple bulges", 3.0, 1.1, 42, BELT)))
        t.at("The atmosphere stands still", FadeIn(T("air that never changes", 3.0, -.1, 42, SKY)))
        t.at("what the Sun is doing", FadeIn(T("no solar activity", 3.0, -1.3, 42, GOLD_)))

    def p_engine_6(self, t):
        o = np.array([-3.0, -.55, 0])
        assert round((MU * (225 * 60 / TAU) ** 2) ** (1 / 3) / RE, 1) == 1.9
        self.show([FadeIn(self.globe(o, 1.1, View(0, 25), 0, land=True))], rt=.4)
        t.at("the Moon and the Sun", FadeIn(Circle(.2, color=GREY_A, fill_color=GREY_A, fill_opacity=1).move_to([-6.1, 1.7, 0])), FadeIn(Circle(.6, color=GOLD_, fill_color=GOLD_, fill_opacity=1).move_to([5.7, 1.6, 0])))
        t.at("two hundred and twenty five", FadeIn(Circle(1.1 * 1.06, color=VC, stroke_width=6).move_to(o)), FadeIn(Circle(1.1 * 1.92, color=VEC, stroke_width=6).move_to(o)), FadeIn(T("below 225 min: SGP4", 3.4, .1, 38, VC)), FadeIn(T("225 min or more: SDP4", 3.4, -.8, 36, VEC)))
        t.at("the right part by itself", FadeIn(T("chosen by the program", 3.4, -1.9, 36)))

    def p_engine_7(self, t):
        self.show([HD("the numbers for the Earth")], rt=.4)
        t.at("an old set of numbers", FadeIn(self.key(-4.4, 1.0, VEC)), FadeIn(self.lock(-.6, .9, GREEN)), FadeIn(T("TLE: WGS-72", -4.5, -.3, 34, VEC)), FadeIn(T("SGP4: WGS-72", -.6, -.3, 34, GREEN)))
        t.at("There are better ones", FadeIn(self.lock(4.2, .9, RED)), FadeIn(T("WGS-84", 4.2, -.3, 34, RED)))
        t.at("the result usually", FadeIn(T("newer numbers, worse result", 0, -1.8, 46, RED)))

    def fan(self):
        ax, P = self.chart((-5.4, -2.5), 7.4, 4.5, (0, 7), (0, 24), None, "error (km)", 32)
        for x in range(1, 8):
            ax.add(txt(str(x), 30, GREY_B).move_to(P(x, 0) + .32 * DOWN))
        ax.add(txt("days", 30, GREY_B).move_to(P(7, 0) + [.75, -.32, 0]))
        for y in (10, 20):
            ax.add(txt(str(y), 30, GREY_B).move_to(P(0, y) + .4 * LEFT))
        return ax, P, Polygon(P(0, 1), P(7, 8), P(7, 22), color=RED, fill_color=RED, fill_opacity=.4, stroke_width=3)

    def p_engine_8(self, t):
        ax, P, f = self.fan()
        self.show([FadeIn(ax)], rt=.5)
        t.at("How far is the satellite", FadeIn(T("How far off?", 4.4, 1.0, 46, VEC)))
        t.at("right now and in one week", FadeIn(T("now?", 4.4, -.1, 44)), FadeIn(T("in a week?", 4.4, -.9, 44)))

    def p_engine_9(self, t):
        ax, P, f = self.fan()
        self.show([FadeIn(ax)], rt=.4)
        t.at("about one kilometre", FadeIn(Dot(P(0, 1), radius=.14, color=VEC)), FadeIn(T("at the epoch:", 4.4, .9, 42)), FadeIn(T("1 km at best", 4.4, .1, 46, VEC)))

    def p_engine_10(self, t):
        ax, P, f = self.fan()
        self.show([FadeIn(ax), FadeIn(Dot(P(0, 1), radius=.12, color=VEC))], rt=.4)
        t.at("one to three kilometres", FadeIn(f), FadeIn(T("+1 to 3 km", 4.5, 1.2, 44, RED)), FadeIn(T("per day", 4.5, .5, 40, RED)))
        t.at("measured with lasers", FadeIn(Line(P(0, 1), P(7, 11.5), color=VEC, stroke_width=7)), FadeIn(T("lasers: +1.5 km", 4.6, -.6, 38, VEC)))
        t.at("ten or twenty kilometres", FadeIn(T("week: 10–20 km", 4.55, -1.7, 34)))

    def p_engine_11(self, t):
        self.show([FadeIn(self.tle())], rt=.4)
        t.at("a field that tells you", FadeIn(T("a field for the error?", 0, -.4, 46)))
        t.at("No, there isn't", FadeIn(T("none", 0, -1.3, 56, RED)), rt=.5)
        t.at("look at the epoch first", FadeIn(self.tle([(1, 19, 32, VEC)])), FadeIn(T("look at the epoch first", 0, -2.4, 46, VEC)))

    def p_engine_12(self, t):
        self.show([HD("two satellites, two TLEs")], rt=.4)
        c = [np.array([-4.3, .1, 0]), np.array([-2.5, .3, 0])]
        t.at("With an error of kilometres", *[FadeIn(Circle(1.25, color=k, fill_color=k, fill_opacity=.25, stroke_width=4).move_to(p)) for p, k in zip(c, (VC, RED))], *[FadeIn(sat(p, 1.1)) for p in c])
        t.at("nearly all of them would be false", FadeIn(T("many false warnings", 3.2, 1.0, 42, RED)))
        t.at("good for a first look", FadeIn(T("good for a first look", 3.2, -.2, 42, GREEN)))
        t.at("nobody should fly away", FadeIn(T("not for an escape", 3.2, -1.4, 42, RED)))

    def p_engine_13(self, t):
        self.show([HD("good enough")], rt=.4)
        t.at("rises above your house", FadeIn(T("When does it rise above my house?", 0, .9, 46)))
        t.at("more than seven of them", FadeIn(T("1 km = 0.13 seconds of flight", 0, -.6, 50, GREEN)))
        assert round(1 / np.linalg.norm(V0), 2) == .13

    def p_engine_14(self, t):
        ax, P, f = self.fan()
        self.show([FadeIn(ax), FadeIn(f)], rt=.5)
        self.rows(t, (("it's fast", "a fast formula", GREEN), ("about one kilometre", "1 km at the epoch", VEC), ("one to three kilometres", "+1 to 3 km per day", RED), ("never tells you", "the TLE is silent", GREY_A)), x=4.6, y=1.4, dy=1.05, size=32)

    # ============================================================ 6 TEME
    def p_frame_1(self, t):
        self.show([FadeIn(T("SGP4", -4.6, .6, 60, GREEN))], rt=.4)
        t.at("three numbers for the position", FadeIn(arrow2([-3.4, .7, 0], [-1.6, 1.1, 0], WHITE)), FadeIn(tex(r"\mathbf r = (r_x, r_y, r_z)\ \text{km}", size=52, color=RC).move_to([2.0, 1.2, 0])))
        t.at("three for the velocity", FadeIn(arrow2([-3.4, .5, 0], [-1.6, 0, 0], WHITE)), FadeIn(tex(r"\mathbf v = (v_x, v_y, v_z)\ \text{km/s}", size=52, color=VC).move_to([2.0, 0, 0])))
        t.at("In which frame", FadeIn(T("In which frame?", 0, -1.8, 54, VEC)))

    FV = View(25, 22)

    def axes3(self, v, L=1.75, labels=True, th=None):
        g = VGroup(self.ray(v, np.array([1.0, 0, 0]), 1, L, VEC, 8), self.ray(v, np.array([0, 1.0, 0]), 1, L, WHITE, 8), self.ray(v, np.array([0, 0, 1.0]), 1, L, WHITE, 8))
        return g

    def p_frame_2(self, t):
        a = ValueTracker(0)
        v = self.FV.at((-3.4, -.6, 0), 1.35)
        g = always_redraw(lambda: self.globe(v.o, v.s, v, a.get_value(), land=True))
        self.show([FadeIn(g)], rt=.5)
        self.add(g)
        t.at("You can read it here", FadeIn(T("TEME", 3.4, 1.0, 80, VEC)))
        t.at("in the centre of the Earth", FadeIn(self.axes3(v)))
        t.at("it doesn't turn with the Earth", a.animate(rate_func=linear).set_value(1.6), FadeIn(T("does not turn", 3.4, -.3, 44)), rt=2.2)
        t.at("a cousin of our still frame", FadeIn(T("a cousin of ECI", 3.4, -1.3, 44)))
        self.stop(g)

    def p_frame_3(self, t):
        self.show([], rt=.2)
        t.at("true equator", FadeIn(T("True Equator, Mean Equinox", 0, 2.3, 46, VEC)))
        q = np.linspace(0, TAU, 400)
        c = np.array([-3.6, -.5, 0])
        slow = VMobject(color=VEC, stroke_width=7).set_points_as_corners([c + [2.0 * np.cos(x), .8 * np.sin(x), 0] for x in q])
        nod = VMobject(color=SKY, stroke_width=5).set_points_as_corners([c + [(2.0 + .16 * np.cos(16 * x)) * np.cos(x), (.8 + .16 * np.cos(16 * x)) * np.sin(x), 0] for x in q])
        t.at("goes around in a slow circle", Create(slow), rt=1.4)
        t.at("it also nods a little", Create(nod), FadeIn(T("path of the axis (sketch)", -3.6, -2.2, 32, GREY_B)), rt=1.4)
        t.at("you say true", FadeIn(T("both: true", 3.6, .3, 48, SKY)))
        t.at("you say mean", FadeIn(T("circle only: mean", 3.6, -.9, 48, VEC)))

    def p_frame_4(self, t):
        v = self.FV.at((-3.4, -.6, 0), 1.35)
        self.show([FadeIn(self.globe(v.o, v.s, v, .6, land=True))], rt=.4)
        t.at("the z axis", FadeIn(self.ray(v, np.array([0, 0, 1.0]), 1, 1.8, SKY, 9)), FadeIn(T("z: the real axis", 3.4, 1.0, 44, SKY)))
        t.at("the x axis", FadeIn(self.ray(v, np.array([1.0, 0, 0]), 1, 1.8, VEC, 9)), FadeIn(T("x: near the equinox", 3.4, 0, 44, VEC)))
        t.at("It's a mix", FadeIn(T("a mix, only for SGP4", 3.4, -1.3, 40)))

    def from_north(self, lab=True, c=(-3.3, -.4), R=1.35):
        """From above the North Pole: Greenwich at theta from the x axis of TEME."""
        c = np.array([c[0], c[1], 0.0])
        u = np.array([np.cos(TH0), np.sin(TH0), 0])
        g = VGroup(self.globe(c, R, View(-90, 90), TH0, land=True), Line(c, c + 2.6 * RIGHT, color=VEC, stroke_width=7), Line(c, c + 2.3 * u, color=GREEN, stroke_width=7),
                   VMobject(color=THC, stroke_width=8).set_points_as_corners([c + 1.75 * np.array([np.cos(q), np.sin(q), 0]) for q in np.linspace(0, TH0, 80)]))
        if lab:
            g.add(T("x", c[0] + 2.85, c[1] + .1, 40, VEC), T("Greenwich", *(c + 2.3 * u)[:2] + np.array([.6, -.3]), 34, GREEN), tex(r"\theta", size=60, color=THC).move_to(c + [-1.5, 1.5, 0]))
        return g

    def p_frame_5(self, t):
        self.show([HD("Why this mix?")], rt=.4)
        t.at("you only turn about z", FadeIn(self.from_north()), rt=.8)
        t.at("Greenwich mean sidereal time", FadeIn(T("θ = GMST", 3.8, .8, 46, THC)), FadeIn(T(f"at our epoch: {TH0 / D:.1f}°", 3.8, 0, 36)))
        t.at("No tables", FadeIn(T("no tables", 3.8, -1.2, 44, GREEN)))

    def p_frame_6(self, t):
        self.show([HD("from the stars to the ground")], rt=.4)
        t.at("in the frame of the ground", FadeIn(tex(r"\mathbf r_{\text{ground}} =", size=80, color=GREEN).move_to([-3.6, .5, 0])))
        t.at("R three of theta", FadeIn(tex(r"\mathbf R_3(\theta)", size=80, color=THC).move_to([.55, .5, 0])))
        t.at("the position in T E M E", FadeIn(tex(r"\mathbf r_{\text{TEME}}", size=80, color=VEC).move_to([3.7, .45, 0])))
        t.at("built both parts already", FadeIn(T("you know both parts from Module 3", 0, -1.5, 42)))

    def p_frame_7(self, t):
        self.show([HD("a colleague says")], rt=.3)
        t.at("almost the same", FadeIn(T("TEME", -3.4, .7, 70, VEC)), FadeIn(tex(r"\approx", size=90).move_to([0, .7, 0])), FadeIn(T("J2000", 3.4, .7, 70, SKY)))
        t.at("Is that all right", FadeIn(T("All right?", 0, -1.3, 54, RED)))

    def p_frame_8(self, t):
        c = np.array([-5.4, -1.9, 0])
        a, b = c + [5.0, 2.3, 0], c + [4.45, 3.15, 0]
        self.show([HD("a satellite in April 2004")], rt=.4)
        t.at("In the two frames", FadeIn(arrow2(c, a, VEC, 8)), FadeIn(arrow2(c, b, SKY, 8)), FadeIn(T("TEME", a[0] + .8, a[1] - .1, 40, VEC)), FadeIn(T("J2000", b[0] + .8, b[1] + .35, 40, SKY)), FadeIn(T("angle: far too large here", -3.0, -2.7, 30, GREY_B)))
        t.at("almost ten kilometres", FadeIn(T("9.8 km apart", 3.7, -.6, 56, RED)))
        t.at("only four years", FadeIn(T("after four years", 3.7, -1.6, 42)))

    def p_frame_9(self, t):
        self.show([HD("and it grows")], rt=.4)
        t.at("the equinox moves on", FadeIn(T("the equinox moves on, every year", 0, 1.1, 46)))
        t.at("all the errors", FadeIn(T("SGP4 at the epoch: 1 km", 0, .1, 46, GREEN)), FadeIn(T("wrong frame: 10 km and more", 0, -.9, 46, RED)))
        t.at("doesn't complain", FadeIn(T("no error message", 0, -2.1, 46, VEC)))

    def p_frame_10(self, t):
        g, ar = self.flow([("TEME",), ("ground",), ("any other", "frame")], .5, [VEC, GREEN, SKY], 3.2, 40)
        self.show([HD("the clean way")], rt=.3)
        t.at("First turn to the ground", FadeIn(g[0]), FadeIn(ar[0]), FadeIn(g[1]), FadeIn(tex(r"\theta", size=60, color=THC).move_to([-2.2, 1.3, 0])))
        t.at("a tested library", FadeIn(ar[1]), FadeIn(g[2]), FadeIn(T("library", 2.2, 1.75, 34)))

    def p_frame_11(self, t):
        self.show([FadeIn(tex(r"\mathbf r_{\text{ground}} = \mathbf R_3(\theta)\,\mathbf r_{\text{TEME}}", size=76).move_to([0, 1.3, 0]))], rt=.5)
        self.rows(t, (("speaks T E M E", "SGP4 speaks TEME", VEC), ("One turn by theta", "one turn, and you are on the ground", GREEN), ("never treat", "TEME is not J2000", RED)), y=-.1, dy=1.0, size=46)

    # ============================================================ 7 ground track
    def p_track_1(self, t):
        o = np.array([-3.2, -2.9, 0])
        self.show([FadeIn(self.horizon(o, 2.2, View(5, 45)))], rt=.5)
        s = np.array([-3.2, 1.7, 0])
        t.at("a weight on a very long string", FadeIn(sat(s, 2.0)), FadeIn(Line(s + .3 * DOWN, [-3.2, -.45, 0], color=WHITE, stroke_width=4)), FadeIn(Dot([-3.2, -.55, 0], radius=.14, color=VEC)))
        a = lambda q: o + 2.2 * np.array([np.sin(q), np.cos(q), 0])
        t.at("it draws a line", Create(VMobject(color=VEC, stroke_width=9).set_points_as_corners([o + [2.2 * np.sin(q), 2.35 - .8 * (1 - np.cos(q * 2)) - .0, 0] for q in np.linspace(-.6, 0, 20)])), rt=1)
        t.at("the ground track", FadeIn(T("ground track", 3.4, .4, 56, VEC)))

    def p_track_2(self, t):
        self.show([HD("the Earth stands still")], rt=.4)
        v = View(-20, 18).at((-3.0, -.6, 0), 1.5)
        orb = InSpace(Conic.radii(RE + 420, RE + 420), 51.6, 0)
        t.at("a circle in one plane", FadeIn(self.globe(v.o, v.s, v, 0, land=True)), FadeIn(self.space_path(v, orb.curve() * 1.25, VC, 6)), FadeIn(T("orbit", 3.4, .8, 44, VC)))
        t.at("a circle around the ball", FadeIn(self.space_path(v, orb.curve() / np.linalg.norm(orb.at(0)) * 1.005, VEC, 7)), FadeIn(T("track", 3.4, 0, 44, VEC)))
        t.at("it meets its own beginning", FadeIn(T("closed after one turn", 3.4, -1.2, 40)))

    def still(self, P, x0=-120, c=VEC, sw=7):
        """The track over an Earth that does not turn."""
        orb = InSpace(Conic.radii(RE + 420, RE + 420), 51.6, 0)
        q = np.array([orb.dir(u) for u in np.linspace(0, TAU, 160)])
        lo = np.unwrap(np.arctan2(q[:, 1], q[:, 0])) / D - 180
        return VMobject(color=c, stroke_width=sw).set_points_as_corners([P(a, b) for a, b in zip(lo, np.arcsin(q[:, 2]) / D)])

    def p_track_3(self, t):
        g, P = self.wmap()
        self.show([FadeIn(g), HD("the same circle, on a flat map")], rt=.5)
        t.at("looks like a wave", Create(self.still(P), rate_func=linear), rt=2.4)
        t.at("cut open the ball", FadeIn(T("the ball, cut open", -3.7, -2.4, 40, VEC)))

    HH = (10.0, 53.55)

    def north(self):
        g, P = self.wmap((-30, 45), (35, 62), 12.6, (0, -.6))
        return g, P

    def p_track_4(self, t):
        g, P = self.north()
        self.show([FadeIn(g)], rt=.5)
        t.at("about fifty two degrees", FadeIn(T("inclination: about 52°", -3.2, 2.35, 40, VC)))
        t.at("Hamburg lies", FadeIn(Dot(P(*self.HH), radius=.13, color=VEC)), FadeIn(T("Hamburg: 53.5° N", 3.4, 2.35, 40, VEC)))

    def p_track_5(self, t):
        g, P = self.north()
        self.show([FadeIn(g), FadeIn(Dot(P(*self.HH), radius=.13, color=VEC)), FadeIn(T("Hamburg", P(*self.HH)[0] + .1, P(*self.HH)[1] + .4, 34, VEC))], rt=.4)
        k = min(range(len(ALL)), key=lambda i: 0)
        best = min(np.flatnonzero(GG[:, 0] > 51.75), key=lambda i: abs(GG[i, 1] - 10))
        T0 = GT[best]
        q = [geo(ecef(x)) for x in np.linspace(T0 - 330, T0 + 330, 60)]
        q = [(b, a) for a, b, _ in q if -30 < b < 45 and 35 < a < 62]
        t.at("The highest latitude", Create(VMobject(color=VC, stroke_width=8).set_points_as_corners([P(*x) for x in q])), FadeIn(T("the track turns back here", 0, 2.35, 40, VC)), rt=1.4)
        t.at("about two hundred kilometres", FadeIn(T("about 200 km south of Hamburg", 1.2, P(0, 38)[1], 38)))

    def p_track_6(self, t):
        g, P = self.wmap()
        self.show([FadeIn(g), FadeIn(self.still(P, sw=6))], rt=.5)
        L = Line(P(-180, 51.6), P(180, 51.6), color=VC, stroke_width=5)
        t.at("read the inclination", FadeIn(L), FadeIn(self.span(P(-20, 0), P(-20, 51.6), VC)), FadeIn(T("height of the wave = inclination", 0, 2.4, 42, VC)))

    def first(self, P, k=0, c=VEC, sw=7, back=0):
        return self.track(P, UPX[k][0] - back, UPX[k + 1][0], c, sw)

    def p_track_7(self, t):
        g, P = self.wmap()
        self.show([FadeIn(g)], rt=.5)
        t.at("let the Earth turn again", Create(self.track(P, X0[0], X1[0] - 1100, VEC, 7)), rt=2)       # it stops before the answer
        t.at("crosses the equator once more", FadeIn(Dot(P(X0[1], 0), radius=.15, color=VEC)))
        t.at("further to the east", FadeIn(T("the same place?   east?   west?", 0, 2.4, 44, VEC)))

    def p_track_8(self, t):
        g, P = self.wmap()
        self.show([FadeIn(g), FadeIn(self.first(P, sw=5)), FadeIn(Dot(P(X0[1], 0), radius=.13, color=VEC))], rt=.4)
        t.at("Further to the west", FadeIn(Dot(P(X1[1], 0), radius=.15, color=VC)), FadeIn(T("further west", -3.6, 2.4, 44, VC)), rt=.6)
        t.at("The Earth turns below it", FadeIn(arrow2([1.5, 2.4, 0], [3.0, 2.4, 0], GREEN, 9)), FadeIn(T("the Earth turns", 4.8, 2.4, 36, GREEN)))
        t.at("the track lands", Create(self.first(P, 1, VC)), rt=1.6)

    def p_track_9(self, t):
        self.show([HD("How far to the west?")], rt=.4)
        t.at("almost ninety three minutes", FadeIn(T("one turn: 92.8 min", 0, 1.1, 48, VC)))
        t.at("about fifteen degrees", FadeIn(T("the Earth: 15° per hour", 0, 0, 48)))
        t.at("twenty three point three", FadeIn(tex(r"23.3^\circ", size=96, color=VEC).move_to([0, -1.5, 0])))

    def p_track_10(self, t):
        g, P = self.wmap((-180, -100), (-14, 14), 12.6, (0, .1))
        self.show([FadeIn(g)], rt=.4)
        q = lambda k, c: self.track(P, UPX[k][0] - 200, UPX[k][0] + 200, c, 8)
        t.at("The first crossing", FadeIn(q(0, VEC)), FadeIn(Dot(P(X0[1], 0), radius=.15, color=VEC)), FadeIn(T("133.4° west", P(X0[1], 0)[0] + 1.8, P(0, -5)[1], 38, VEC)))
        t.at("the next one", FadeIn(q(1, VC)), FadeIn(Dot(P(X1[1], 0), radius=.15, color=VC)), FadeIn(T("157.0° west", P(X1[1], 0)[0] - 1.6, P(0, 5)[1], 38, VC)))
        t.at("twenty three point six degrees", FadeIn(T("SGP4: 23.6°", -2.6, -2.6, 44)))
        t.at("where does the rest come from", FadeIn(T("0.3° more?", 3.2, -2.6, 44, RED)))

    def p_track_11(self, t):
        self.show([HD("the missing part")], rt=.4)
        t.at("five degrees per day", FadeIn(T("the belt: 5° per day, to the west", 0, 1.1, 46, BELT)))
        t.at("fifteen and a half turns", FadeIn(T("15.5 turns per day", 0, .1, 46, VC)))
        t.at("Five divided by", FadeIn(tex(r"\frac{5^\circ}{15.5} \approx 0.3^\circ", size=84, color=VEC).move_to([0, -1.6, 0])))

    def p_track_12(self, t):
        g, P = self.wmap()
        self.show([FadeIn(g)], rt=.4)
        t.at("about two thousand six hundred", FadeIn(self.first(P, sw=5)), FadeIn(self.first(P, 1, VC, 5)), FadeIn(self.span(P(X1[1], 0), P(X0[1], 0), RED)), FadeIn(T("one step: 2600 km", -3.4, 2.4, 42, RED)))
        t.at("After about fifteen turns", *[FadeIn(self.first(P, k, GREY_B, 4)) for k in range(2, 14)], FadeIn(T("15 turns: once around", 3.4, 2.4, 42)), rt=1.6)

    def p_track_13(self, t):
        g, P = self.wmap()
        self.show([FadeIn(g)], rt=.4)
        t.at("the step gets bigger", FadeIn(T("higher: slower, larger steps", 0, 2.4, 42)))
        t.at("one single point", FadeIn(Dot(P(19, 0), radius=.2, color=VEC)), FadeIn(Circle(.42, color=VEC, stroke_width=6).move_to(P(19, 0))), FadeIn(T("television satellite", P(19, 0)[0] + .4, P(0, -17)[1], 38, VEC)))

    def p_track_14(self, t):
        g, P = self.wmap()
        self.show([FadeIn(g)], rt=.4)
        k = next(k for k, (a, b) in enumerate(zip(UPX, UPX[1:])) if 30 < a[1] < 45)
        t.at("the longitude jumps", FadeIn(self.first(P, k)), FadeIn(T("+180° to −180°", 0, 2.4, 44)))
        q = [geo(ecef(x))[1::-1] for x in np.linspace(UPX[k][0], UPX[k + 1][0], 120)]
        i = next(i for i, (a, b) in enumerate(zip(q, q[1:])) if abs(a[0] - b[0]) > 180)
        t.at("a straight line", Create(Line(P(*q[i]), P(*q[i + 1]), color=RED, stroke_width=9)), rt=.8)
        t.at("the edge of the paper", FadeIn(T("only the edge", 4.8, 2.4, 38, RED)))

    def p_track_15(self, t):
        g, P = self.wmap()
        self.show([FadeIn(g), FadeIn(self.first(P, sw=5))], rt=.5)
        t.at("Its height is the inclination", FadeIn(T("height: the inclination", -3.3, 2.4, 40, VEC)))
        t.at("it steps to the west", FadeIn(self.first(P, 1, VC, 5)), FadeIn(T("each turn: a step west", 3.5, 2.4, 40, VC)))

    # ============================================================ 8 which way is up
    def scene_up(self, el=40 * D, L=5.2, o=(-4.6, -2.1)):
        o = np.array([o[0], o[1], 0.0])
        s = o + L * np.array([np.cos(el), np.sin(el), 0])
        gr = Line([-6.9, o[1], 0], [6.9, o[1], 0], color=GROUND, stroke_width=8)
        return o, s, VGroup(gr, self.antenna(o + [0, -.0, 0], .8, .4))

    def p_up_1(self, t):
        g, P = self.north()
        self.show([FadeIn(g)], rt=.5)
        t.at("an antenna on the ground", FadeIn(self.antenna(P(11, 48) , .7)), rt=.6)
        t.at("how high it stands", FadeIn(T("How high in my sky?", 0, 2.35, 48, VEC)))

    def p_up_2(self, t):
        o, s, g = self.scene_up()
        a = ValueTracker(0)
        c = o + [0, .1, 0]
        ang = always_redraw(lambda: VGroup(Line(c, c + 3.8 * np.array([np.cos(a.get_value()), np.sin(a.get_value()), 0]), color=VEC, stroke_width=7), sat(c + 4.1 * np.array([np.cos(a.get_value()), np.sin(a.get_value()), 0]), 1.6)))
        self.show([FadeIn(g)], rt=.4)
        t.at("the elevation", FadeIn(T("elevation", 4.4, 1.9, 52, VEC)), FadeIn(ang))
        self.add(ang)
        t.at("it's zero", FadeIn(T("horizon: 0°", 4.4, .8, 44)))
        t.at("ninety degrees", a.animate.set_value(PI / 2 - .02), FadeIn(T("overhead: 90°", 4.4, 0, 44)), rt=1.4)
        self.stop(ang)
        t.at("below zero", FadeIn(T("below 0: hidden", 4.4, -.8, 40, RED)))

    def p_up_3(self, t):
        v = View(5, 0).at((-3.4, -2.0, 0), 1.9)
        self.show([FadeIn(self.horizon(v.o, v.s, v))], rt=.4)
        p = v.p(site(48, 11, 0)[1])
        s = np.array([.5, 1.2, 0])
        t.at("from you to the satellite", FadeIn(sat(s, 1.6)), FadeIn(Dot(p, radius=.12, color=VEC)), FadeIn(arrow2(p, s + [-.3, -.25, 0], VEC, 9)))
        t.at("the position of the satellite minus", FadeIn(arrow2(v.o, s + [-.05, -.3, 0], RC, 6)), FadeIn(arrow2(v.o, p, GREEN, 6)), FadeIn(tex(r"\mathbf d = \mathbf r_{\text{sat}} - \mathbf r_{\text{antenna}}", size=54).move_to([3.9, -.3, 0])))
        t.at("in the frame of the ground", FadeIn(T("both: frame of the ground", 3.7, -1.5, 34, GREEN)))

    EO, EA, EB = np.array([-3.4, -2.3, 0]), 2.9, 2.0

    def flat_earth(self):
        q = np.linspace(-.2, PI + .2, 100)
        g = VGroup(Polygon(*[self.EO + [self.EA * np.cos(u), self.EB * np.sin(u), 0] for u in q], color=LAND, fill_color=EARTH, fill_opacity=1, stroke_width=5), Line(self.EO + 3.1 * LEFT, self.EO + 3.1 * RIGHT, color=GREY_B, stroke_width=4),
                   T("drawn far too flat", -3.4, 2.55, 30, GREY_B))
        for m in g:
            m.audit_ok = True
        return g

    def place(self, u=50 * D):
        return self.EO + np.array([self.EA * np.cos(u), self.EB * np.sin(u), 0]), unit(np.array([self.EB * np.cos(u), self.EA * np.sin(u), 0]))

    def p_up_4(self, t):
        p, n = self.place()
        self.show([FadeIn(self.flat_earth())], rt=.4)
        t.at("straight up", FadeIn(Dot(p, radius=.13, color=VEC)), FadeIn(T("Which way is up?", 3.6, 1.0, 44, VEC)))
        d = unit(p - self.EO)
        t.at("from the centre of the Earth", FadeIn(Line(self.EO, p + 1.3 * d, color=RC, stroke_width=7)), FadeIn(T("from the centre?", 3.6, 0, 42, RC)))

    def p_up_5(self, t):
        p, n = self.place()
        d = unit(p - self.EO)
        self.show([FadeIn(self.flat_earth()), FadeIn(Dot(p, radius=.13, color=VEC)), FadeIn(Line(self.EO, p + 1.3 * d, color=RC, stroke_width=4))], rt=.4)
        x = p - (p[1] - self.EO[1]) / n[1] * n
        w = np.array([-n[1], n[0], 0])
        t.at("at a right angle to the ground", FadeIn(Line(p - 1.1 * w, p + 1.1 * w, color=GREY_A, stroke_width=5)), Create(Line(x, p + 1.5 * n, color=VEC, stroke_width=8)))
        t.at("misses the centre", FadeIn(Dot(self.EO, radius=.12, color=RC)), FadeIn(T("misses the centre", 3.7, 1.0, 40)))
        t.at("the geodetic latitude", FadeIn(T("geodetic latitude", 3.7, -.1, 46, VEC)), FadeIn(T("the one on every map", 3.7, -.8, 36, GREY_A)))

    def p_up_6(self, t):
        self.show([HD("small angle, wrong town")], rt=.4)
        t.at("a fifth of a degree", FadeIn(T("up to 0.19°", 0, .9, 60, VEC)))
        t.at("about twenty kilometres", FadeIn(T("the antenna: about 20 km off", 0, -.8, 52, RED)))

    def p_up_7(self, t):
        o, s, g = self.scene_up()
        c = o + [0, .1, 0]
        e = 40 * D
        d = np.array([np.cos(e), np.sin(e), 0])
        self.show([FadeIn(g)], rt=.4)
        t.at("make it one long", FadeIn(arrow2(c, c + 4 * d, VEC, 9)), FadeIn(sat(c + 5.3 * d, 1.4)), FadeIn(T("length 1", *(c + 2.2 * d + [-.7, .75, 0])[:2], 34, VEC)))
        t.at("how much of it points up", FadeIn(arrow2(c + [4 * d[0], 0, 0], c + 4 * d, GREEN, 9)), FadeIn(T("part that points up", 2.0, c[1] + 4 * d[1] / 2 - .5, 34, GREEN)))
        t.at("with the dot product", FadeIn(tex(r"\sin(\text{el}) = \hat{\mathbf u}\cdot\frac{\mathbf d}{\|\mathbf d\|}", size=62).move_to([3.9, 1.4, 0])))

    def p_up_8(self, t):
        self.show([HD("two tests")], rt=.4)
        t.at("straight above", FadeIn(arrow2([-3.6, -.9, 0], [-3.6, 1.2, 0], VEC, 10)), FadeIn(T("sin = 1,  90°", -3.6, -1.8, 44, GREEN)))
        t.at("at the horizon", FadeIn(arrow2([2.4, -.9, 0], [4.8, -.9, 0], VEC, 10)), FadeIn(T("sin = 0,  0°", 3.6, -1.8, 44, GREEN)))
        t.at("Good", FadeIn(T("both right", 0, -2.8, 40)))

    def p_up_9(self, t):
        o, s, g = self.scene_up()
        c = o + [0, .1, 0]
        e = 40 * D
        d = np.array([np.cos(e), np.sin(e), 0])
        self.show([FadeIn(g), FadeIn(Line(c, c + 4.6 * d, color=VEC, stroke_width=8)), FadeIn(sat(c + 5.0 * d, 1.5)), FadeIn(VMobject(color=THC, stroke_width=8).set_points_as_corners([c + 1.7 * np.array([np.cos(q), np.sin(q), 0]) for q in np.linspace(0, e, 20)]))], rt=.5)
        t.at("above your horizon", FadeIn(T("elevation", -1.7, -1.5, 40, THC)))
        t.at("the arrow to the satellite", FadeIn(T("arrow to the satellite", 3.9, 1.4, 38, VEC)))
        t.at("the direction straight up", FadeIn(arrow2(c + [0, .8, 0], c + [0, 3.4, 0], GREEN, 9)), FadeIn(T("up: geodetic", 3.9, .6, 38, GREEN)))

    # ============================================================ 9 the pass
    PM = (-45, 50), (22, 62)

    def pass_map(self, t0=None, t1=None):
        g, P = self.wmap(*self.PM, 11.9, (0, -.55))
        return g, P

    def p_pass_1(self, t):
        g, P = self.pass_map()
        self.show([FadeIn(g)], rt=.5)
        t.at("Our antenna stands", FadeIn(self.antenna(P(11, 48), .6)), FadeIn(T("48° N, 11° E", -3.4, 2.4, 44, VEC)))
        t.at("the ninth of December", FadeIn(T("9 December 2019", 3.4, 2.4, 44)))

    def flown(self, P, t1, c=VC):
        return self.track(P, RISE, t1, c, 8, n=40)

    def p_pass_2(self, t):
        g, P = self.pass_map()
        self.show([FadeIn(g), FadeIn(self.antenna(P(11, 48), .6))], rt=.4)
        la, lo, _ = geo(ecef(RISE))
        t.at("comes up over the horizon", FadeIn(sat(P(lo, la), 1.6)), FadeIn(T("16:36  rises in the west", -3.0, 2.4, 42, VC)))
        t.at("two thousand three hundred", FadeIn(DashedLine(P(lo, la), P(11, 49.5), color=VEC, stroke_width=5)), FadeIn(T("over 2300 km away", 3.9, 2.4, 42, VEC)))

    def el_chart(self, mask=False):
        ax, P = self.chart((-5.4, -2.5), 8.0, 4.4, (0, 11), (0, 60), None, "elevation (degrees)", 32)
        for x in (2, 4, 6, 8, 10):
            ax.add(txt(str(x), 30, GREY_B).move_to(P(x, 0) + .32 * DOWN))
        ax.add(txt("minutes", 30, GREY_B).move_to(P(11, 0) + [.95, -.32, 0]))
        for y in (20, 40, 60):
            ax.add(txt(str(y), 30, GREY_B).move_to(P(0, y) + .4 * LEFT))
        return ax, P

    def el_curve(self, P, a=RISE, b=SET, c=VC, sw=8):
        m = (PT >= a) & (PT <= b)
        return self.curve(P, (PT[m] - RISE) / 60, PE[m], c, sw)

    def p_pass_3(self, t):
        ax, P = self.el_chart()
        self.show([FadeIn(ax)], rt=.4)
        t.at("almost the same speed", FadeIn(T("steady speed", 4.8, 1.4, 36, VC)))
        t.at("does it also climb", FadeIn(T("steady climb?", 4.8, .4, 36, VEC)))

    def p_pass_4(self, t):
        ax, P = self.el_chart()
        self.show([FadeIn(ax)], rt=.4)
        t.at("first two and a half minutes", Create(self.el_curve(P, b=0)), FadeIn(T("to 13°", 5.0, -.9, 42, VC)), rt=1.6)
        t.at("In the next three minutes", Create(self.el_curve(P, 0, TOP_, VEC)), rt=1.6)
        t.at("goes up to fifty two", FadeIn(T("to 52°", 5.0, 1.0, 42, VEC)))

    def p_pass_5(self, t):
        ax, P = self.el_chart()
        self.show([FadeIn(ax), FadeIn(self.el_curve(P, b=TOP_))], rt=.4)
        t.at("five hundred and twenty kilometres", FadeIn(Dot(P((TOP_ - RISE) / 60, PE.max()), radius=.13, color=VEC)), FadeIn(T("520 km away", 4.9, 1.3, 38, VEC)))
        t.at("it goes down again", Create(self.el_curve(P, TOP_)), rt=1.6)
        t.at("less than eleven minutes", FadeIn(T("10.8 minutes", 4.9, .1, 42)))

    def p_pass_6(self, t):
        g, P = self.pass_map()
        self.show([FadeIn(g), FadeIn(self.antenna(P(11, 48), .6)), FadeIn(self.flown(P, SET))], rt=.5)
        t.at("Less than eleven minutes", FadeIn(T("one pass: less than 11 minutes", 0, 2.4, 46, VEC)))

    def p_pass_7(self, t):
        o = np.array([-4.8, -1.9, 0])
        air = Rectangle(width=13.6, height=1.0, color=SKY, fill_color=SKY, fill_opacity=.18, stroke_width=0).move_to([0, -1.4, 0])
        air.audit_ok = True
        self.show([FadeIn(air), FadeIn(Line([-6.9, -1.9, 0], [6.9, -1.9, 0], color=GROUND, stroke_width=8)), FadeIn(self.antenna(o, .7, .8))], rt=.4)
        e = np.array([np.cos(8 * D), np.sin(8 * D), 0])
        u = np.array([np.cos(60 * D), np.sin(60 * D), 0])
        c = o + [0, .25, 0]
        t.at("through a lot of air", FadeIn(Line(c, c + 6.0 * e, color=RED, stroke_width=8)), FadeIn(Line(c, c + 3.6 * u, color=GREEN, stroke_width=8)), FadeIn(T("a long way through the air", 2.6, -2.55, 38, RED)))
        t.at("trees and houses", FadeIn(VGroup(*[Triangle(color=GREEN, fill_color="#2f6b45", fill_opacity=1, stroke_width=2).scale(.32).move_to([x, -1.62, 0]) for x in (-1.6, -1.1)], Rectangle(width=.7, height=.6, color="#c98d5b", fill_color="#c98d5b", fill_opacity=1, stroke_width=0).move_to([-.2, -1.6, 0]))))
        t.at("at fifteen degrees", FadeIn(DashedLine(c, c + 7.4 * np.array([np.cos(15 * D), np.sin(15 * D), 0]), color=VEC, stroke_width=6)), FadeIn(T("for example 15°", 4.6, .95, 38, VEC)))
        t.at("the elevation mask", FadeIn(T("elevation mask", 2.4, 2.0, 50, VEC)))

    def masked(self, P):
        return VGroup(Line(P(0, 15), P(11, 15), color=VEC, stroke_width=6))

    def p_pass_8(self, t):
        ax, P = self.el_chart()
        self.show([FadeIn(ax), FadeIn(self.el_curve(P))], rt=.4)
        t.at("a mask of fifteen degrees", FadeIn(self.masked(P)), FadeIn(T("mask: 15°", 5.0, -.6, 40, VEC)))
        t.at("How much is left", FadeIn(T("How much is left?", 4.6, 1.2, 32)))

    def p_pass_9(self, t):
        ax, P = self.el_chart()
        m = PT[PE > 15]
        self.show([FadeIn(ax), FadeIn(self.el_curve(P, c=GREY_B, sw=6)), FadeIn(self.masked(P))], rt=.3)
        t.at("About five minutes", FadeIn(self.el_curve(P, m[0], m[-1], GREEN, 11)), FadeIn(T(f"{MASKED:.0f} minutes", 5.0, 1.0, 48, GREEN)), rt=.6)
        t.at("low in the sky", FadeIn(T("the rest: too low", 4.7, -.6, 34, GREY_A)))

    def day_chart(self):
        ax, P = self.chart((-5.8, -2.3), 11.4, 3.9, (-.2, 23.8), (0, 90), None, "elevation (degrees)", 32)
        for x in range(0, 24, 4):
            ax.add(txt(str(x), 30, GREY_B).move_to(P(x, 0) + .32 * DOWN))
        ax.add(txt("hours", 30, GREY_B).move_to(P(22.8, 0) + .32 * DOWN))
        for y in (30, 60, 90):
            ax.add(txt(str(y), 30, GREY_B).move_to(P(-.2, y) + .4 * LEFT))
        g = VGroup()
        for a, b in ALL:
            m = (DT >= a) & (DT <= b + 20)
            g.add(self.curve(P, DT[m] / 3600, np.maximum(0, DE[m]), VC, 6))
        return ax, P, g

    def p_pass_10(self, t):
        ax, P, g = self.day_chart()
        self.show([FadeIn(ax)], rt=.4)
        t.at("There are seven passes", FadeIn(g), FadeIn(T("7 passes", 2.0, 2.0, 46, VC)))
        t.at("about fifteen hours", FadeIn(self.span(P(1.9, 45), P(16.6, 45), RED)), FadeIn(T("15 hours: nothing", *(P(9.2, 57))[:2], 40, RED)))

    def p_pass_11(self, t):
        v = View(-20, 18).at((-3.2, -.5, 0), 1.6)
        a = ValueTracker(-20 * D)
        orb = InSpace(Conic.radii(RE + 420, RE + 420), 51.6, -70)
        u = site(48, 0, 0)[1]
        dot = lambda: VGroup(*([Dot(v.p(R3(a.get_value()).T @ u), radius=.15, color=VEC)] if (R3(a.get_value()).T @ u) @ v.toward > 0 else []))
        g = always_redraw(lambda: VGroup(self.globe(v.o, v.s, v, a.get_value(), land=True), self.space_path(v, orb.curve() * 1.12, VC, 9), dot()))
        self.show([FadeIn(g)], rt=.5)
        self.add(g)
        t.at("carries your antenna around", a.animate(rate_func=linear).set_value(20 * D), FadeIn(T("your antenna", 3.6, .9, 44, VEC)), rt=2)
        t.at("the orbit comes by", FadeIn(T("the orbit", 3.6, .1, 44, VC)))
        t.at("then it turns away", a.animate(rate_func=linear).set_value(90 * D), rt=2.4)
        self.stop(g)

    def p_pass_12(self, t):
        ax, P, g = self.day_chart()
        self.show([FadeIn(ax), FadeIn(g)], rt=.4)
        t.at("about seventy minutes", FadeIn(T("70 minutes a day", 0, 1.2, 46, VC)))
        t.at("only twenty six", FadeIn(Line(P(-.2, 15), P(23.8, 15), color=VEC, stroke_width=5)), FadeIn(T("above 15°: 26 minutes", 0, .3, 46, VEC)))

    def p_pass_13(self, t):
        self.show([HD("one chain")], rt=.3)
        it = [("Read the columns", "TLE", VEC), ("Let S G P four", "SGP4", GREEN), ("Turn it by theta", "turn by θ", THC), ("Subtract your antenna", "− antenna", RC), ("take the angle", "angle", VC)]
        for k, (cue, s, c) in enumerate(it):
            x = -5.4 + 2.7 * k
            b = VGroup(RoundedRectangle(width=2.15, height=1.3, corner_radius=.15, color=c, stroke_width=5).move_to([x, .3, 0]), T(s, x, .3, 32, c))
            t.at(cue, FadeIn(b), *([FadeIn(arrow2([x - 1.62, .3, 0], [x - 1.1, .3, 0], WHITE, 6, .18))] if k else []))
        t.at("has its own trap", FadeIn(T("five small steps, five traps", 0, -1.6, 46)))

    def p_pass_14(self, t):
        ax, P = self.el_chart()
        m = PT[PE > 15]
        self.show([FadeIn(ax), FadeIn(self.el_curve(P, c=GREY_B, sw=6))], rt=.5)
        t.at("only about ten minutes", FadeIn(T("about 10 minutes", 4.7, 1.2, 34)))
        t.at("An elevation mask", FadeIn(self.masked(P)), FadeIn(self.el_curve(P, m[0], m[-1], GREEN, 11)))
        t.at("more than half", FadeIn(T("less than half left", 4.7, -.2, 34, GREEN)))

    # ============================================================ recap
    def p_recap_1(self, t):
        self.show([FadeIn(self.tle())], rt=.5)
        self.rows(t, (("by their columns", "read by columns", VEC), ("the hidden points", "put the hidden points back", WHITE), ("check the last digit", "check the last digit", GREEN)), y=-.35, dy=.95, size=46)

    def p_recap_2(self, t):
        ax, P, c = self.osc_chart()
        self.show([FadeIn(ax), FadeIn(c.set_stroke(opacity=.5))], rt=.4)
        t.at("mean values", FadeIn(Line(P(0, 0), P(3, 0), color=VEC, stroke_width=8)), FadeIn(T("mean values", 4.7, 1.0, 42, VEC)))
        t.at("only work together", FadeIn(T("only with SGP4", 4.6, .1, 38, GREEN)))
        t.at("an error of kilometres", FadeIn(T("else: km wrong", 4.6, -1.0, 38, RED)))

    def p_recap_3(self, t):
        self.show([], rt=.2)
        self.rows(t, (("about a kilometre", "SGP4: 1 km at the epoch", GREEN), ("from day to day", "then +1 to 3 km per day", RED)), y=1.6, dy=.95, size=46)
        t.at("One turn by theta", FadeIn(tex(r"\mathbf r_{\text{ground}} = \mathbf R_3(\theta)\,\mathbf r_{\text{TEME}}", size=74, color=VEC).move_to([0, -1.2, 0])))

    def p_recap_4(self, t):
        g, P = self.wmap()
        self.show([FadeIn(g)], rt=.4)
        t.at("steps to the west", *[FadeIn(self.first(P, k, (VEC, VC, SKY)[k], 5)) for k in range(3)], FadeIn(T("the track steps west", -3.4, 2.4, 42, VC)), rt=1.2)
        t.at("how high the satellite stands", FadeIn(T("elevation, minutes", 3.6, 2.4, 42, VEC)))

    def p_recap_5(self, t):
        self.show([HD("now you")], rt=.4)
        self.rows(t, (("nine functions", "nine functions:  gnclab check m04.L4", WHITE), ("In derivation D eight", "D8: elevation, round Earth", VEC), ("fly against S G P four", "your program against SGP4", GREEN), ("write down what you expect", "first write down what you expect", RED)), y=1.4, dy=1.05, size=44)

    def p_recap_6(self, t):
        self.show([HD("Module 4")], rt=.4)
        for k, (cue, s, c, m) in enumerate((("why it turns", "it turns", BELT, self.fat((-4.4, .3), .95)), ("why it sinks", "it sinks", SKY, VGroup(self.globe((0, .3), .8, View(20, 0), 0, land=True), VMobject(color=RED, stroke_width=6).set_points_as_corners([[(1.75 - .0235 * q) * np.cos(q), .3 + (1.75 - .0235 * q) * np.sin(q), 0] for q in np.linspace(0, 6 * TAU * .97, 500)]))), ("in two lines", "in two lines", VEC, T("TLE", 4.5, .3, 80, VEC)))):
            t.at(cue, FadeIn(m), FadeIn(T(s, (-4.4, 0, 4.5)[k], -2.2, 42, c)))

    def p_recap_7(self, t):
        g = np.random.default_rng(3)
        x = np.linspace(-5.6, 5.6, 36)
        y = .2 + .9 * np.sin(.75 * x)
        self.show([HD("Where do these numbers come from?")], rt=.4)
        t.at("Radars and telescopes measure", FadeIn(VGroup(*[Dot([a, b + g.normal(0, .3), 0], radius=.08, color=GREY_A) for a, b in zip(x, y)])), FadeIn(T("ten days of measurements", 0, -1.5, 42, GREY_A)))
        t.at("finds one orbit", Create(VMobject(color=VEC, stroke_width=8).set_points_as_corners([[a, .2 + .9 * np.sin(.75 * a), 0] for a in np.linspace(-6, 6, 100)])), rt=1.6)
        t.at("That's Module five", FadeIn(T("Module 5: the best estimate", 0, -2.5, 46, VEC)))
