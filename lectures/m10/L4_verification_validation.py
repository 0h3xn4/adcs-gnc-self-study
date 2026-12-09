"""m10.L4 - Verification and validation (animated lecture).

Built on the approved M01 lectures and M10 L2 (same layout grid, helpers and colours):

- heading band   y in [3.0, 3.75]           (chapter heading only)
- content area   x in [-6.6, 6.6], y in [-3.1, 2.8]
- citation band  y < -3.25, bottom right    (never content)

Rules kept by the code (as in M01-M10):

- a slide changes only at the start of a say block (cross-fade, never empty);
- every number on screen is computed with numpy / scipy from the same values the narration uses
  (asserted below): a toy campaign with a small and a true input spread, the binomial scatter of the
  pass fraction for p = 0.95 and n = 40, 400, the Clopper-Pearson, Wilson and Wald intervals for
  37 of 40 and 40 of 40 passes, and the zero-failure / one-failure campaign sizes 230 and 388
  (R = 0.99, C = 0.9, both stated in the lesson);
- after every animation a layout check reports content outside the grid, text below the phone
  minimum sizes and lines thinner than 4.

Examiner rule (gnclab/content/m10.py, lesson m10 L4): the lecture never shows or says the real-valued
n of derivation D7 (it shows only the lesson's inequality R^n <= 1 - C and a computed curve), the Wilson
centre or half-width (D8, drill g_wilson: only the lesson's quadratic idea is named, the intervals are
drawn as computed bars for n = 40, which is not a drill size), the beta-quantile parameters of
Clopper-Pearson, the closed-form one-sided zero-failure bound (drill g_zero_fail_bound), sigma = b/sqrt(3)
with numbers (drill g_uniform_std) or any fraction outside k sigma (drill g_three_sigma: the toy campaign
uses a true spread of 2.2 sigma of the limit and shows counts of one sample only). It does not answer the
lesson's "Check yourself" questions or the notebook question on p = 0.97 with n = 30, 100, 300 (the
lecture uses p = 0.95, n = 40, 400), and it does not describe how the grader checks the functions.

Course conventions (lessons m10 L1-L4): R-01 is the lesson's hover requirement; R = pass probability to
show, C = confidence, k passes in n runs, p-hat = k/n, alpha = 1 - C (two-sided intervals use alpha/2).
Every cited narration block is listed in L4_verification_validation.sources.md.
"""

import re

from manim import *
from manim.animation.animation import prepare_animation
import numpy as np
from scipy import stats

from gnclab.lecture_anim import (GAP, QUESTION_PAUSE, SENTENCE_PAUSE, TONES, LectureScene, agenda,
                                 course_map)

# ----------------------------------------------------------------------------
# layout grid (scene units; frame 14.22 x 8)
# ----------------------------------------------------------------------------
HEAD_Y0, HEAD_Y1 = 3.0, 3.75
CX0, CX1, CY0, CY1 = -6.6, 6.6, -3.1, 2.8
CBOX = (CX0, CX1, CY0, CY1)


def center_of(box):
    return np.array([(box[0] + box[1]) / 2, (box[2] + box[3]) / 2, 0.0])


# colours (one meaning each, the whole lecture)
NC = GREY_B          # neutral captions, axes
TRU = GREEN          # reality, passes
EST = "#58c4dd"      # model, software, verification
THR = YELLOW         # numbers to remember, highlights
GRV = RED            # failures, faults

# sizes (phone minimum: MathTex 44, Text 30, stroke 4)
MT = 50
MS = 44
TX = 32
TS = 30
SW = 7

PAUSE = 1.5          # prediction pause (intended silence)
QPAUSE = 2.6         # quick-check pause (intended silence)

# ----------------------------------------------------------------------------
# numbers (numpy / scipy only)
# ----------------------------------------------------------------------------
Z95 = float(stats.norm.ppf(0.975))


def cp_interval(k, n, alpha=0.05):
    """Clopper-Pearson by its definition (bisection on the binomial tails, no beta quantiles)."""
    def solve(f):
        lo, hi = 0.0, 1.0
        for _ in range(80):
            mid = (lo + hi) / 2
            if f(mid):
                hi = mid
            else:
                lo = mid
        return (lo + hi) / 2
    pl = 0.0 if k == 0 else solve(lambda p: stats.binom.sf(k - 1, n, p) >= alpha / 2)    # P(X >= k) = a/2
    pu = 1.0 if k == n else solve(lambda p: stats.binom.cdf(k, n, p) <= alpha / 2)       # P(X <= k) = a/2
    return pl, pu


def wilson(k, n, z=Z95):
    """Both roots of (p_hat - p)^2 = z^2 p (1 - p) / n (numerically, with numpy.roots)."""
    ph = k / n
    r = np.sort(np.roots([1 + z * z / n, -(2 * ph + z * z / n), ph * ph]).real)
    return float(r[0]), float(r[1])


def wald(k, n, z=Z95):
    ph = k / n
    h = z * np.sqrt(ph * (1 - ph) / n)
    return ph - h, ph + h


# chapter 4: 37 passes in 40 runs, 95 %
K1, N1 = 37, 40
CP1, WI1, WA1 = cp_interval(K1, N1), wilson(K1, N1), wald(K1, N1)
assert f"{CP1[0]:.3f}" == "0.796" and f"{CP1[1]:.3f}" == "0.984"
assert abs(stats.binom.sf(K1 - 1, N1, CP1[0]) - 0.025) < 1e-9
assert f"{WI1[0]:.3f}" == "0.801" and f"{WI1[1]:.3f}" == "0.974"
assert f"{WA1[0]:.3f}" == "0.843" and f"{WA1[1]:.3f}" == "1.007"
assert WI1[1] - WI1[0] < CP1[1] - CP1[0]          # Wilson shorter here
assert WA1[1] > 1.0                                # Wald leaves [0, 1]
# 40 of 40
CP2, WI2, WA2 = cp_interval(40, 40), wilson(40, 40), wald(40, 40)
assert WA2[1] - WA2[0] == 0.0                      # Wald: zero width at p_hat = 1
assert WI2[0] < 0.95 and CP2[0] < 0.95             # the others keep a real lower bound
assert abs(WI2[1] - 1) < 1e-9 and abs(CP2[1] - 1) < 1e-12

# chapter 4: scatter of the pass fraction, true p = 0.95
P_TRUE = 0.95
SPREAD = {}
for _n in (40, 400):
    _lo, _hi = stats.binom.ppf([0.025, 0.975], _n, P_TRUE)
    SPREAD[_n] = (_lo / _n, _hi / _n)
assert np.allclose(SPREAD[40], (0.875, 1.0)) and np.allclose(SPREAD[400], (0.9275, 0.97))

# chapter 5: zero failures and one failure (lesson: 230 and 388 for R = 0.99, C = 0.9)
R_EX, C_EX = 0.99, 0.9
_n = np.arange(1, 1000)
N0 = int(_n[R_EX ** _n <= 1 - C_EX][0])
N1F = int(_n[stats.binom.cdf(1, _n, 1 - R_EX) <= 1 - C_EX][0])
assert N0 == 230 and N1F == 388

# chapter 3: toy campaign, 200 runs, max hover error = |normal sample| (generic numbers)
_rng = np.random.default_rng(7)
_u = _rng.standard_normal(200)
ERR_SMALL = np.abs(0.030 * _u)
ERR_TRUE = np.abs(0.045 * _u)
LIMIT = 0.1
F_SMALL = int((ERR_SMALL > LIMIT).sum())
F_TRUE = int((ERR_TRUE > LIMIT).sum())
assert F_SMALL == 0 and F_TRUE > 0
YJIT = _rng.uniform(-1, 1, 200)

# chapter 2: R-01 example trace (generic second-order decay with small noise)
T_R = np.linspace(0, 8, 401)
E_R = 0.35 * np.exp(-0.9 * T_R) * np.cos(2.2 * T_R) + 0.012 * np.sin(7.3 * T_R)
assert np.abs(E_R[T_R >= 3]).max() < 0.1 and np.abs(E_R).max() > 0.3

# chapter 2: traceability matrix (rows: requirements, columns: tests)
REQS = ["R-01", "R-02", "R-03", "R-04"]
TESTS = ["T1", "T2", "T3", "T4"]
LINKS = {(0, 0), (0, 1), (1, 1), (3, 2)}
GAPS = [i for i in range(4) if not any((i, j) in LINKS for j in range(4))]
ORPH = [j for j in range(4) if not any((i, j) in LINKS for i in range(4))]
assert GAPS == [2] and ORPH == [3]

# ----------------------------------------------------------------------------
# drawing helpers (as in M10 L2)
# ----------------------------------------------------------------------------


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


def plot_box(x0, x1, y0, y1, color=NC):
    """Two axes (left and bottom) of a small plot."""
    return VGroup(ok(Line([x0, y0, 0], [x1 + 0.1, y0, 0], color=color, stroke_width=4)),
                  ok(Line([x0, y0, 0], [x0, y1 + 0.1, 0], color=color, stroke_width=4)))


def curve(xs, ys, x0, x1, y0, y1, xr, yr, color, sw=5, opacity=1.0):
    X = x0 + (np.asarray(xs) - xr[0]) / (xr[1] - xr[0]) * (x1 - x0)
    Y = y0 + (np.asarray(ys) - yr[0]) / (yr[1] - yr[0]) * (y1 - y0)
    return polyline(np.stack([X, Y, np.zeros_like(X)], 1), color, sw, opacity)


def rocket(c, s=1.0, color=WHITE):
    """A generic launcher silhouette (sketch)."""
    def P(x, y):
        return c + s * np.array([x, y, 0])
    body = ok(Polygon(P(-0.22, -1.2), P(0.22, -1.2), P(0.22, 0.7), P(0.0, 1.2), P(-0.22, 0.7),
                      stroke_color=color, stroke_width=4, fill_color="#2a3b55", fill_opacity=1))
    fins = VGroup(ok(Polygon(P(-0.22, -0.7), P(-0.5, -1.25), P(-0.22, -1.2), stroke_color=color, stroke_width=4,
                             fill_color="#2a3b55", fill_opacity=1)),
                  ok(Polygon(P(0.22, -0.7), P(0.5, -1.25), P(0.22, -1.2), stroke_color=color, stroke_width=4,
                             fill_color="#2a3b55", fill_opacity=1)))
    flame = ok(Polygon(P(-0.15, -1.25), P(0.15, -1.25), P(0.0, -1.75), stroke_color=THR, stroke_width=4,
                       fill_color=THR, fill_opacity=0.8))
    return VGroup(flame, body, fins)


def bars(xs, hs, x0, x1, y0, y1, xr, yr, width, color, fill=0.85, stroke=0):
    """Vertical bars (one per value), in plot coordinates."""
    g = VGroup()
    for x, h in zip(xs, hs):
        X = x0 + (x - xr[0]) / (xr[1] - xr[0]) * (x1 - x0)
        H = (h - yr[0]) / (yr[1] - yr[0]) * (y1 - y0)
        r = Rectangle(width=width, height=max(H, 0.001), stroke_width=stroke, fill_color=color, fill_opacity=fill)
        r.move_to([X, y0 + max(H, 0.001) / 2, 0])
        r.audit_ok = True
        g.add(r)
    return g


class Lecture(LectureScene):
    lecture_id = "m10.L4"
    title = "Verification and validation"

    # -- checks (as in M01-M10) -------------------------------------------------------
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

    # -- timing helpers (as in M01-M10) -----------------------------------------------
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
        self.ch_two()
        self.ch_reqs()
        self.ch_mc()
        self.ch_sure()
        self.ch_zero()
        self.ch_hil()
        self.ch_recap()

    # ==================================================================
    # shared pictures
    # ==================================================================
    def fan(self, c, w=4.6, h=2.4, n=14, seed=2, sw=4, opacity=0.8):
        """Dispersed trajectories of a launcher (sketch, computed curves)."""
        rng = np.random.default_rng(seed)
        g = VGroup()
        s = np.linspace(0, 1, 40)
        for _ in range(n):
            a = 1.0 + 0.18 * rng.standard_normal()
            b = 0.10 * rng.standard_normal()
            x = c[0] + w * s
            y = c[1] + h * (1 - (1 - s) ** 2) * a + h * b * s ** 2
            g.add(polyline(np.stack([x, y, np.zeros_like(x)], 1), EST, sw, opacity))
        return g

    def matrix_grid(self, c, cw=1.25, rh=0.62, labels=True, fs=TS):
        """Traceability matrix: requirement rows, test columns, a dot per link."""
        x0 = c[0] - 2 * cw + cw / 2
        y0 = c[1] + 1.5 * rh
        cells = VGroup()
        for i in range(4):
            for j in range(4):
                r = Rectangle(width=cw, height=rh, stroke_color=NC, stroke_width=4).move_to([x0 + j * cw, y0 - i * rh, 0])
                r.audit_ok = True
                cells.add(r)
        dots = VGroup(*[ok(Dot([x0 + j * cw, y0 - i * rh, 0], radius=0.13, color=EST)) for i, j in sorted(LINKS)])
        rl = VGroup()
        tl = VGroup()
        if labels:
            rl = VGroup(*[Text(REQS[i], font_size=fs, color=WHITE).next_to([x0 - cw / 2, y0 - i * rh, 0], LEFT, buff=0.2)
                          for i in range(4)])
            tl = VGroup(*[Text(TESTS[j], font_size=fs, color=WHITE).move_to([x0 + j * cw, y0 + rh * 0.95, 0])
                          for j in range(4)])
        return cells, dots, rl, tl, (x0, y0)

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

        rk = rocket(np.array([-5.4, -1.0, 0]), s=0.9)
        fan = self.fan(np.array([-5.1, -1.0, 0]), w=5.0, h=2.0, n=16)
        name = Text("Ares I (NASA): Monte Carlo trajectories", font_size=TS, color=WHITE)
        name.move_to([0, 2.45, 0])
        self.fitw(name, CX1 - CX0 - 0.4)
        sketch = Text("sketch", font_size=TS, color=NC).move_to([-1.4, -2.4, 0])
        steps = VGroup(chip("vary inputs", THR, w=3.3, h=0.85, fs=TS), chip("simulate", EST, w=3.3, h=0.85, fs=TS),
                       chip("statistics", TRU, w=3.3, h=0.85, fs=TS)).arrange(DOWN, buff=0.45)
        steps.move_to([4.4, 0.1, 0])
        sarr = VGroup(*[ok(arrow2(steps[i].get_bottom(), steps[i + 1].get_top(), NC, 5, 0.16)) for i in range(2)])
        loop = ok(CurvedArrow(steps[1].get_right() + np.array([0.05, -0.1, 0]),
                              steps[0].get_right() + np.array([0.05, 0.1, 0]), angle=1.6, color=NC, stroke_width=5))
        many = Text("many times", font_size=TS, color=NC).next_to(steps[2], DOWN, buff=0.3)
        txt = ("Welcome to Module ten, lesson four. It is the last lesson of the course. To design the launch vehicle "
               "Ares one, NASA engineers ran Monte Carlo trajectory simulations. Each run varies every uncertainty "
               "at random, from the engines to the winds. Then they loop many times, and compile the statistics.")
        with self.S(txt, cite="Hanson & Beard 2010, §1.1, p. 4, Fig. 1; §2.4.1–2.4.2, pp. 15–16; §4.5, p. 29") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(card, shift=0.3 * UP), run_time=1.5)
            self.at(t, max(0.0, T[2][0] - 0.2))
            self.play(FadeOut(card), FadeIn(rk), FadeIn(name), run_time=1.2)
            self.at(t, T[3][0])
            self.play(FadeIn(steps[0]), LaggedStart(*[Create(f) for f in fan], lag_ratio=0.08), FadeIn(sketch),
                      run_time=2.2)
            self.play(GrowArrow(sarr[0]), FadeIn(steps[1]), run_time=0.9)
            self.at(t, T[4][0])
            self.play(Create(loop), FadeIn(many), run_time=1.0)
            self.play(GrowArrow(sarr[1]), FadeIn(steps[2]), run_time=0.9)

        # where we are --------------------------------------------------------
        h_map = band_title("Where you are")
        cmap = course_map(self.lecture_id)
        self.mark_small(cmap)
        if cmap.height > CY1 - CY0 - 0.3:
            cmap.scale_to_fit_height(CY1 - CY0 - 0.3)
        cmap.move_to(center_of(CBOX))
        mods, ltitle, lessons = cmap
        txt = ("You are in the last lesson of Module ten. Lesson three moved the inner loop into C. Today you answer "
               "the final question. How do you know that it all works?")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_map), FadeIn(cmap)], rt=1.2)
            self.play(Indicate(lessons[3], color=YELLOW, scale_factor=1.08), run_time=1.4)
            self.at(t, T[1][0])
            self.play(Indicate(lessons[2], color=GREY_B, scale_factor=1.06), run_time=1.2)

        # recap of M10 L3 -------------------------------------------------------
        h_back = band_title("From lesson 3")
        th = self.l3_thumbs()
        txt = ("First, a short look back. Your Python design model and your C flight code must give the same answers, "
               "within a tolerance. Flight code has no dynamic memory and no recursion, and every function returns a "
               "status. And it never outputs an invalid number, because one bad value corrupts every later step.")
        with self.S(txt, cite="course model, lesson m10 L3") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(h_back)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(th[k], scale=0.9), run_time=1.0)

        # goals ---------------------------------------------------------------
        h_goal = band_title("After this lecture you can")
        goals = VGroup(
            Text("1 · tell verification from validation", font_size=TX),
            Text("2 · write a verifiable requirement,", font_size=TX),
            Text("     and trace it to tests", font_size=TX),
            Text("3 · size a Monte Carlo campaign,", font_size=TX),
            Text("     and say how sure you are", font_size=TX),
            Text("4 · say what changes from SIL to HIL", font_size=TX),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.24)
        self.fitw(goals, CX1 - CX0 - 0.3)
        for k in (2, 4):
            goals[k].shift(0.6 * RIGHT)
        goals.move_to(center_of(CBOX))
        txt = ("By the end, you can do four things. Tell verification from validation. Write a requirement you can "
               "verify, and trace it to tests. Size a Monte Carlo campaign, and say how sure you are. And say what "
               "changes from SIL to HIL.")
        with self.S(txt, tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.swap([FadeIn(h_goal)], rt=0.8)
            for k, grp in enumerate((goals[0:1], goals[1:3], goals[3:5], goals[5:6])):
                self.at(t, max(0.0, T[k + 1][0] - 0.2))
                self.play(FadeIn(grp, shift=0.2 * RIGHT), run_time=0.9)

        h_route = band_title("The plan")
        route = agenda(["Two questions", "Requirements you can verify", "Monte Carlo campaigns",
                        "How sure are you?", "Zero failures", "From SIL to HIL", "Recap"])
        route.move_to(center_of(CBOX))
        with self.S("Here is the plan. Six ideas, then a recap.") as t:
            self.swap([FadeIn(h_route)], rt=0.6)
            self.seq(t, [(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in route], lag_ratio=0.35), 2.2)])

    def l3_thumbs(self):
        cw = (CX1 - CX0) / 3
        out = []

        def cap(i, mob):
            self.fitw(mob, cw - 0.2)
            return mob.move_to([CX0 + cw * i + cw / 2, -2.35, 0])

        def mid(i):
            return np.array([CX0 + cw * i + cw / 2, 0.5, 0])

        def two(a, b):
            return VGroup(Text(a, font_size=TS), Text(b, font_size=TS)).arrange(DOWN, buff=0.12)
        # 1: Python model <-> C code
        c = mid(0)
        py = chip("Python", EST, w=2.2, h=0.8, fs=TS).move_to(c + np.array([0, 1.0, 0]))
        cc = chip("C", THR, w=2.2, h=0.8, fs=TS).move_to(c + np.array([0, -1.0, 0]))
        ar = VGroup(ok(arrow2(py.get_bottom() + np.array([-0.4, -0.05, 0]), cc.get_top() + np.array([-0.4, 0.05, 0]),
                              NC, 5, 0.18)),
                    ok(arrow2(cc.get_top() + np.array([0.4, 0.05, 0]), py.get_bottom() + np.array([0.4, -0.05, 0]),
                              NC, 5, 0.18)))
        out.append(VGroup(py, cc, ar, cap(0, two("same answers,", "within a tolerance"))))
        # 2: the rules
        c = mid(1)
        rules = VGroup(Text("no malloc", font_size=TS, color=WHITE), Text("no recursion", font_size=TS, color=WHITE),
                       Text("status codes", font_size=TS, color=WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        rules.move_to(c)
        out.append(VGroup(rules, cap(1, two("flight code", "rules"))))
        # 3: never NaN / Inf
        c = mid(2)
        nan = Text("NaN, Inf", font_size=TX, color=GRV).move_to(c + np.array([0.45, 0, 0]))
        xc = c + np.array([-1.25, 0, 0])
        x = VGroup(ok(Line(xc + np.array([-0.35, 0.35, 0]), xc + np.array([0.35, -0.35, 0]), color=GRV, stroke_width=8)),
                   ok(Line(xc + np.array([-0.35, -0.35, 0]), xc + np.array([0.35, 0.35, 0]), color=GRV, stroke_width=8)))
        out.append(VGroup(nan, x, cap(2, two("never output", "NaN or Inf"))))
        return out

    # ==================================================================
    # 1 · Two questions
    # ==================================================================
    def ch_two(self):
        hd = self.heading("1 · Two questions")
        lx, rx = -3.3, 3.3
        lt = Text("verification", font_size=36, color=EST, weight="BOLD").move_to([lx, 2.3, 0])
        rt = Text("validation", font_size=36, color=TRU, weight="BOLD").move_to([rx, 2.3, 0])
        lq = Text("done right?", font_size=TX, color=WHITE).move_to([lx, 1.5, 0])
        rq = Text("the right product?", font_size=TX, color=WHITE).move_to([rx, 1.5, 0])
        shalls = VGroup()
        for i in range(3):
            y = 0.5 - 0.75 * i
            line = Text("shall …", font_size=TS, color=NC).move_to([lx - 0.5, y, 0])
            tick = ok(VMobject(stroke_color=TRU, stroke_width=7).set_points_as_corners(
                [[lx + 0.6, y, 0], [lx + 0.85, y - 0.25, 0], [lx + 1.35, y + 0.3, 0]]))
            shalls.add(VGroup(line, tick))
        ev = Text("objective evidence", font_size=TS, color=EST).move_to([lx, -2.25, 0])
        div = ok(Line([0, 2.6, 0], [0, -2.8, 0], color=GREY_D, stroke_width=4))
        dr = drone_side(np.array([rx, -0.2, 0]), s=0.75, ang=-8 * DEGREES)
        wind = VGroup(*[ok(Line([rx - 2.6, 0.6 - 0.5 * i, 0], [rx - 1.6, 0.6 - 0.5 * i, 0], color=NC, stroke_width=4))
                        for i in range(3)])
        env = Text("intended environment", font_size=TS, color=TRU).move_to([rx, -2.25, 0])
        txt = ("Two questions sound alike, but they are not. Verification asks, was the product done right? It gives "
               "objective evidence that every requirement in the specification is met. Validation asks, was the right "
               "product done? Does it work as expected in its intended environment?")
        with self.S(txt, cite="NASA SE Handbook Rev 2, §5.4, p. 116") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(div)], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(lt), FadeIn(lq), run_time=0.9)
            self.at(t, T[2][0])
            self.play(LaggedStart(*[FadeIn(s) for s in shalls], lag_ratio=0.4), FadeIn(ev), run_time=1.6)
            self.at(t, T[3][0])
            self.play(FadeIn(rt), FadeIn(rq), run_time=0.9)
            self.at(t, T[4][0])
            self.play(FadeIn(dr), FadeIn(wind), FadeIn(env), run_time=1.2)

        # model vs measurement
        x0, x1, y0, y1 = -5.6, 5.6, -2.3, 1.6
        ax = plot_box(x0, x1, y0, y1)
        tt = np.linspace(0, 10, 300)
        mod = 0.5 + 0.35 * np.exp(-0.35 * tt) * np.cos(1.3 * tt)
        meas_t = np.linspace(0.2, 9.8, 34)
        rng = np.random.default_rng(5)
        meas = 0.5 + 0.40 * np.exp(-0.30 * meas_t) * np.cos(1.22 * meas_t + 0.1) + 0.02 * rng.standard_normal(34)
        cm = curve(tt, mod, x0, x1, y0, y1, (0, 10), (0, 1), EST, 6)
        X = x0 + meas_t / 10 * (x1 - x0)
        Y = y0 + meas * (y1 - y0)
        dots = VGroup(*[ok(Dot([a, b, 0], radius=0.07, color=WHITE)) for a, b in zip(X, Y)])
        lm = Text("model", font_size=TS, color=EST).move_to([3.6, 1.9, 0])
        lr = Text("measured, for example flight data", font_size=TS, color=WHITE).move_to([0, 2.45, 0])
        self.fitw(lr, CX1 - CX0 - 0.4)
        lt2 = Text("time", font_size=TS, color=NC).move_to([x1 - 0.4, y0 - 0.4, 0])
        txt = ("For a simulation model, validation asks how well the model reflects reality. So you compare it with "
               "measurements, for example with flight data.")
        with self.S(txt, cite="Gundy-Burlet 2013, §III, p. 3; Hanson & Beard 2010, §3, p. 19") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ax), FadeIn(lt2)], keep=[hd], rt=0.9)
            self.play(Create(cm), FadeIn(lm), run_time=1.5)
            self.at(t, T[1][0])
            self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.05), FadeIn(lr), run_time=1.8)

        # Monte Carlo lives inside the model
        bub = ok(RoundedRectangle(width=6.6, height=4.2, corner_radius=0.4, stroke_color=EST, stroke_width=6,
                                  fill_color="#13253d", fill_opacity=1).move_to([-2.4, -0.4, 0]))
        bl = Text("the model", font_size=TX, color=EST).move_to([-2.4, 1.35, 0])
        rng = np.random.default_rng(11)
        runs = VGroup(*[ok(Dot([-2.4 + 2.7 * a, -0.6 + 1.3 * b, 0], radius=0.08, color=TRU))
                        for a, b in rng.uniform(-1, 1, (60, 2))])
        need = VGroup(Text("depends on:", font_size=TS, color=WHITE),
                      Text("input uncertainties", font_size=TS, color=THR),
                      Text("system model", font_size=TS, color=THR)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        need.move_to([4.4, 0.6, 0])
        real = Text("reality", font_size=TX, color=TRU).move_to([4.4, -1.7, 0])
        txt = ("A Monte Carlo campaign lives inside the model. Its result depends on correct input uncertainties, "
               "and on a correct model of the system.")
        with self.S(txt, cite="Hanson & Beard 2010, §1.2, p. 5") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(bub), FadeIn(bl)], keep=[hd], rt=1.0)
            self.play(LaggedStart(*[FadeIn(r) for r in runs], lag_ratio=0.02), run_time=1.4)
            self.at(t, T[1][0])
            self.play(FadeIn(need), run_time=1.0)
            self.play(FadeIn(real), run_time=0.8)

        q = Text("all runs pass: model validated?", font_size=TX, color=WHITE).move_to([0, 2.45, 0])
        self.fitw(q, CX1 - CX0 - 0.4)
        txt = "Time for a quick check. A thousand runs all pass. Is the model now validated?"
        with self.S(txt, tone="question") as t:
            self.play(FadeIn(q), run_time=0.8)
        self.wait(QPAUSE)

        gapl = ok(arrow2([1.0, -1.7, 0], [3.4, -1.7, 0], GRV, 6, 0.22))
        cross = VGroup(ok(Line([2.0, -1.35, 0], [2.7, -2.05, 0], color=GRV, stroke_width=9)),
                       ok(Line([2.0, -2.05, 0], [2.7, -1.35, 0], color=GRV, stroke_width=9)))
        ans = VGroup(Text("verified: in the model", font_size=TS, color=EST),
                     Text("validated: by reality", font_size=TS, color=TRU)).arrange(DOWN, buff=0.15)
        ans.move_to([3.5, -2.65, 0])
        self.fitw(ans, 6.0)
        txt = ("No. The runs verify the design inside the model. Only a comparison with reality validates the model.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(need), run_time=0.6)
            self.at(t, T[1][0])
            self.play(GrowArrow(gapl), Create(cross), run_time=1.0)
            self.play(FadeIn(ans[0]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(ans[1]), run_time=0.8)
        key = Text("requirements: verification · reality: validation", font_size=TX, color=THR).move_to([0, 2.45, 0])
        self.fitw(key, CX1 - CX0 - 0.4)
        with self.S("Verification checks against the requirements. Validation checks against the real world.",
                    cite="NASA SE Handbook Rev 2, §5.4, p. 116; Gundy-Burlet 2013, §III, p. 3", tone="key") as t:
            self.play(FadeOut(q), FadeIn(key), run_time=0.8)

    # ==================================================================
    # 2 · Requirements you can verify
    # ==================================================================
    def ch_reqs(self):
        hd = self.heading("2 · Requirements you can verify")
        bad = Text("“The vehicle shall hover precisely.”", font_size=TX, color=WHITE).move_to([0, 1.7, 0])
        self.fitw(bad, CX1 - CX0 - 0.4)
        strike = ok(Line(bad.get_left() + 0.1 * LEFT, bad.get_right() + 0.1 * RIGHT, color=GRV, stroke_width=7))
        words = VGroup(chip("quickly", GRV, w=2.6, h=0.8, fs=TS), chip("easily", GRV, w=2.6, h=0.8, fs=TS),
                       chip("precisely", GRV, w=2.6, h=0.8, fs=TS)).arrange(RIGHT, buff=0.5).move_to([0, -0.3, 0])
        unv = Text("unverifiable terms", font_size=TX, color=GRV).move_to([0, -1.6, 0])
        txt = ("Here is a requirement. The vehicle shall hover precisely. Can you verify it? NASA's requirement "
               "checklist calls words like quickly and easily unverifiable. The same goes for precisely.")
        with self.S(txt, cite="NASA SE Handbook Rev 2, App. C.4, p. 239") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd)], rt=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(bad), run_time=1.0)
            self.at(t, T[3][0])
            self.play(FadeIn(words[0]), FadeIn(words[1]), FadeIn(unv), run_time=1.0)
            self.at(t, T[4][0])
            self.play(FadeIn(words[2]), Create(strike), run_time=1.0)

        # the good requirement, built in parts
        parts = VGroup(
            Text("R-01  In hover at 1 m, with the sensor noise of Table 2,", font_size=TS, color=NC),
            Text("the position error shall stay within 0.1 m on each axis,", font_size=TS, color=WHITE),
            Text("for t ≥ 3 s after engagement.", font_size=TS, color=EST),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        self.fitw(parts, CX1 - CX0 - 0.4)
        parts.move_to([0, 1.9, 0])
        x0, x1, y0, y1 = -5.6, 5.6, -2.7, 0.6
        yr = (-0.4, 0.4)

        def P(tt, yy):
            return np.array([x0 + tt / 8 * (x1 - x0), y0 + (yy - yr[0]) / (yr[1] - yr[0]) * (y1 - y0), 0])
        ax = VGroup(ok(Line(P(0, 0), P(8.1, 0), color=NC, stroke_width=4)),
                    ok(Line(P(0, -0.4), P(0, 0.42), color=NC, stroke_width=4)))
        band = ok(Polygon(P(3, -0.1), P(8, -0.1), P(8, 0.1), P(3, 0.1), stroke_width=0, fill_color=GREEN,
                          fill_opacity=0.25))
        bl = VGroup(dashed(P(3, -0.1), P(8, -0.1), TRU, 4), dashed(P(3, 0.1), P(8, 0.1), TRU, 4))
        t3 = dashed(P(3, -0.4), P(3, 0.4), EST, 4)
        t3l = MathTex(r"3\ \mathrm s", font_size=MS, color=EST).next_to(P(3, -0.4), RIGHT, buff=0.15).shift(0.25 * UP)
        bandl = MathTex(r"\pm 0.1\ \mathrm m", font_size=MS, color=TRU).move_to(P(6.6, 0.27))
        cv = curve(T_R, E_R, x0, x1, y0, y1, (0, 8), yr, WHITE, 5)
        txt = ("A good requirement gives a measurable value and its tolerance. Our hover requirement also states the "
               "conditions. In hover at one meter, "
               "with the sensor noise of table two, the position error shall stay within zero point one meters on "
               "each axis, from three seconds after engagement.")
        with self.S(txt, cite="NASA SE Handbook Rev 2, App. C.2, p. 236; App. C.4, p. 239; lesson m10 L4 (R-01)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ax)], keep=[hd], rt=0.9)
            self.at(t, T[1][0])
            self.play(FadeIn(parts[0]), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(parts[1]), Create(cv), run_time=1.6)
            self.play(FadeIn(band), FadeIn(bl), FadeIn(bandl), run_time=1.0)
            self.at(t, T[2][0] + 0.78 * (T[2][1] - T[2][0]))
            self.play(FadeIn(parts[2]), Create(t3), FadeIn(t3l), run_time=1.0)

        meth = VGroup(chip("analysis", THR, w=3.6, h=0.8, fs=TS), chip("demonstration", WHITE, w=3.6, h=0.8, fs=TS),
                      chip("inspection", WHITE, w=3.6, h=0.8, fs=TS), chip("test", WHITE, w=3.6, h=0.8, fs=TS)
                      ).arrange_in_grid(rows=2, cols=2, buff=(0.4, 0.25)).move_to([0, 1.75, 0])
        ana = VGroup(Text("analysis includes modeling and simulation:", font_size=TS, color=THR),
                     Text("a Monte Carlo campaign is analysis", font_size=TS, color=THR)).arrange(DOWN, buff=0.15)
        ana.move_to([0, -0.2, 0])
        self.fitw(ana, CX1 - CX0 - 0.4)
        txt = ("Each requirement also gets a verification method. NASA names four. Analysis, demonstration, inspection "
               "and test. Analysis includes modeling and simulation, so a Monte Carlo campaign counts as analysis.")
        with self.S(txt, cite="NASA SE Handbook Rev 2, §5.3, p. 108; §6.1, p. 142") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(meth[0]), FadeIn(meth[1]), FadeIn(meth[2]), FadeIn(meth[3])], keep=[hd], rt=1.0)
            self.at(t, T[3][0])
            self.play(Indicate(meth[0], color=THR, scale_factor=1.1), FadeIn(ana[0]), run_time=1.1)
            self.play(FadeIn(ana[1]), run_time=0.8)

        lad = VGroup(chip("SIL: analysis", THR, w=3.6, h=0.85, fs=TS), chip("HIL: test", WHITE, w=3.6, h=0.85, fs=TS),
                     chip("flight: test", WHITE, w=3.6, h=0.85, fs=TS)).arrange(RIGHT, buff=0.45).move_to([0, -1.6, 0])
        self.fitw(lad, CX1 - CX0 - 0.3)
        larr = VGroup(*[ok(arrow2(lad[i].get_right() + 0.03 * RIGHT, lad[i + 1].get_left() + 0.03 * LEFT, NC, 5, 0.14))
                        for i in range(2)])
        txt = ("So your hover requirement is verified by analysis in SIL. Then real tests with the hardware add the "
               "test method, in HIL and in flight.")
        with self.S(txt, cite="NASA SE Handbook Rev 2, §6.1, p. 142; §5.3, p. 108") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(lad[0]), run_time=0.9)
            self.at(t, T[1][0])
            self.play(GrowArrow(larr[0]), FadeIn(lad[1]), run_time=0.9)
            self.play(GrowArrow(larr[1]), FadeIn(lad[2]), run_time=0.9)

        # traceability matrix
        cells, dots, rl, tl, (mx0, my0) = self.matrix_grid(np.array([-1.6, -0.3, 0]))
        both = ok(DoubleArrow([2.4, 0.9, 0], [2.4, -1.5, 0], color=EST, stroke_width=6, buff=0, tip_length=0.22))
        bothl = VGroup(Text("in both", font_size=TS, color=EST), Text("directions", font_size=TS, color=EST)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.1).next_to(both, RIGHT, buff=0.3)
        mt = Text("verification matrix", font_size=TX, color=WHITE).move_to([0, 2.45, 0])
        txt = ("Traceability links requirements and tests, in both directions. A verification matrix shows how each "
               "requirement is verified. Every dot is one link.")
        with self.S(txt, cite="NASA SE Handbook Rev 2, §6.2, p. 152; App. D, p. 240") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(cells), FadeIn(rl), FadeIn(tl)], keep=[hd], rt=1.0)
            self.play(GrowFromCenter(both), FadeIn(bothl), run_time=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(mt), run_time=0.8)
            self.at(t, T[2][0])
            self.play(LaggedStart(*[FadeIn(d, scale=1.5) for d in dots], lag_ratio=0.25), run_time=1.4)

        q = VGroup(Text("gap: a requirement without a test", font_size=TS, color=WHITE),
                   Text("orphan: a test without a requirement", font_size=TS, color=WHITE)
                   ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([0, -2.6, 0])
        self.fitw(q, CX1 - CX0 - 0.4)
        txt = ("Time for a quick check. A gap is a requirement with no test. An orphan is a test with no requirement. "
               "Can you find both?")
        with self.S(txt, tone="question") as t:
            T = self.sent_times(t, txt, "question")
            self.play(FadeOut(both), FadeOut(bothl), run_time=0.6)
            self.at(t, T[1][0])
            self.play(FadeIn(q[0]), run_time=0.8)
            self.at(t, T[2][0])
            self.play(FadeIn(q[1]), run_time=0.8)
        self.wait(QPAUSE)

        cw, rh = 1.25, 0.62
        grow = ok(Rectangle(width=4 * cw, height=rh, stroke_color=GRV, stroke_width=8)
                  .move_to([mx0 + 1.5 * cw, my0 - GAPS[0] * rh, 0]))
        gcol = ok(Rectangle(width=cw, height=4 * rh, stroke_color=THR, stroke_width=8)
                  .move_to([mx0 + ORPH[0] * cw, my0 - 1.5 * rh, 0]))
        gl = Text("gap", font_size=TX, color=GRV).move_to([3.4, my0 - GAPS[0] * rh, 0])
        ol = Text("orphan", font_size=TX, color=THR).move_to([3.4, my0 + 0.95 * rh, 0])
        txt = "Requirement three has an empty row. It is a gap. And test four checks no requirement. It is an orphan."
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(Create(grow), FadeIn(gl), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Create(gcol), FadeIn(ol), run_time=1.0)

        lad_t = VGroup(Text("Ladee: naming conventions", font_size=TS, color=WHITE),
                       Text("→ manifest of all expected test artifacts", font_size=TS, color=NC),
                       Text("→ trace in both directions", font_size=TS, color=NC)).arrange(DOWN, aligned_edge=LEFT,
                                                                                         buff=0.15)
        lad_t.move_to([0, -0.1, 0])
        self.fitw(lad_t, CX1 - CX0 - 0.4)
        lad_t[0][:5].set_color(EST)
        txt = ("Ladee kept its traceability in order with naming conventions. Its tools listed every expected test artifact, and "
               "kept the trace in both directions.")
        with self.S(txt, cite="Gundy-Burlet 2013, §VI, p. 5") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(lad_t[0])], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(lad_t[1]), run_time=0.9)
            self.play(FadeIn(lad_t[2]), run_time=0.9)
        key = Text("every requirement a test, every test a requirement", font_size=TX, color=THR).move_to([0, 2.0, 0])
        self.fitw(key, CX1 - CX0 - 0.4)
        with self.S("Every requirement needs a test. And every test needs a requirement.", tone="key") as t:
            self.play(FadeIn(key), run_time=0.8)

    # ==================================================================
    # 3 · Monte Carlo campaigns
    # ==================================================================
    def hover_runs(self, x0, x1, y0, y1, n=24, seed=4, spread=1.0):
        rng = np.random.default_rng(seed)
        tt = np.linspace(0, 8, 160)
        g = VGroup()
        for _ in range(n):
            a = 0.30 * (1 + 0.35 * spread * rng.standard_normal())
            z = 0.9 * (1 + 0.3 * spread * rng.standard_normal())
            w = 2.2 * (1 + 0.15 * spread * rng.standard_normal())
            b = 0.025 * spread * rng.standard_normal()
            e = np.clip(a * np.exp(-z * tt) * np.cos(w * tt) + b * (1 - np.exp(-tt)), -0.4, 0.4)
            g.add(curve(tt, e, x0, x1, y0, y1, (0, 8), (-0.4, 0.4), EST, 4, 0.75))
        return g

    def ch_mc(self):
        hd = self.heading("3 · Monte Carlo campaigns")
        x0, x1, y0, y1 = -5.8, 1.4, -2.4, 1.6
        ax = plot_box(x0, x1, y0, y1)
        zl = dashed([x0, (y0 + y1) / 2, 0], [x1, (y0 + y1) / 2, 0], NC, 4)
        one = self.hover_runs(x0, x1, y0, y1, n=1, seed=1, spread=0.0)
        one[0].set_stroke(color=WHITE, width=6, opacity=1)
        many = self.hover_runs(x0, x1, y0, y1, n=24)
        lab1 = Text("nominal run", font_size=TS, color=WHITE).move_to([3.9, 1.2, 0])
        lab2 = VGroup(Text("dispersion", font_size=TS, color=EST), Text("campaign", font_size=TS, color=EST)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.1).move_to([3.9, -0.6, 0])
        el = Text("hover error", font_size=TS, color=NC).move_to([-3.9, 2.25, 0])
        txt = ("One nominal run proves little. Inputs and processes are never completely deterministic. So a "
               "dispersion campaign samples the uncertain parameters, and runs the closed loop many times.")
        with self.S(txt, cite="Hanson & Beard 2010, §1.2, p. 5") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(ax), FadeIn(zl), FadeIn(el)], rt=0.9)
            self.play(Create(one), FadeIn(lab1), run_time=1.5)
            self.at(t, T[2][0])
            self.play(LaggedStart(*[Create(c) for c in many], lag_ratio=0.08), FadeIn(lab2), run_time=2.4)
            self.bring_to_front(one)

        # distributions
        lx, rx = -3.3, 3.3
        uni = VGroup(ok(Line([lx - 2.2, -0.9, 0], [lx + 2.2, -0.9, 0], color=NC, stroke_width=4)),
                     ok(Polygon([lx - 1.4, -0.9, 0], [lx - 1.4, 0.4, 0], [lx + 1.4, 0.4, 0], [lx + 1.4, -0.9, 0],
                                stroke_color=THR, stroke_width=6, fill_color=THR, fill_opacity=0.25)))
        xs = np.linspace(-2.2, 2.2, 120)
        gau = VGroup(ok(Line([rx - 2.2, -0.9, 0], [rx + 2.2, -0.9, 0], color=NC, stroke_width=4)),
                     polyline(np.stack([rx + xs, -0.9 + 1.9 * np.exp(-0.5 * (xs / 0.6) ** 2), 0 * xs], 1), EST, 6))
        ul = VGroup(Text("uniform", font_size=TX, color=THR),
                    Text("only bounds known", font_size=TS, color=NC)).arrange(DOWN, buff=0.12).move_to([lx, -1.8, 0])
        gl = VGroup(Text("normal", font_size=TX, color=EST),
                    Text("for example sensor bias", font_size=TS, color=NC)).arrange(DOWN, buff=0.12).move_to([rx, -1.8, 0])
        who = Text("distributions: from each subsystem's experts", font_size=TS, color=WHITE).move_to([0, 2.0, 0])
        self.fitw(who, CX1 - CX0 - 0.4)
        edge = Text("edges as likely as the middle", font_size=TS, color=THR).move_to([lx, 1.0, 0])
        txt = ("Where do the distributions come from? From the people who know each subsystem. If only the bounds are "
               "known, a uniform distribution is usually a conservative choice. It treats the edges as just as likely as the "
               "middle.")
        with self.S(txt, cite="Hanson & Beard 2010, §2.4, p. 14; §2.3.3, p. 14") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(gau), FadeIn(gl)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(who), run_time=0.9)
            self.at(t, T[2][0])
            self.play(FadeIn(uni), FadeIn(ul), run_time=1.1)
            self.at(t, T[3][0])
            self.play(FadeIn(edge), Indicate(uni[1], color=THR, scale_factor=1.05), run_time=1.2)

        # two worlds again: plant dispersed, controller nominal
        pl = chip("plant", TRU, w=4.6, h=2.6, fs=TX).move_to([-3.2, 0.3, 0])
        pl[1].move_to(pl[0].get_top() + 0.45 * DOWN)
        fs = chip("flight software", EST, w=4.6, h=2.6, fs=TX).move_to([3.2, 0.3, 0])
        fs[1].move_to(fs[0].get_top() + 0.45 * DOWN)
        mp = MathTex(r"m = m_{\rm nom}(1+\epsilon)", font_size=MS, color=TRU).move_to([-3.2, -0.1, 0])
        mn = MathTex(r"m_{\rm nom}", font_size=MS, color=EST).move_to([3.2, -0.1, 0])
        self.fitw(mp, 4.2)
        dl = Text("dispersed", font_size=TS, color=TRU).move_to([-3.2, -2.0, 0])
        nl = Text("nominal, always", font_size=TS, color=EST).move_to([3.2, -2.0, 0])
        txt = ("Here is the rule for this module. The plant gets the dispersed values, but the controller always keeps the nominal "
               "ones, just as in the two worlds of lesson two.")
        with self.S(txt, cite="course rule, lessons m10 L2 and L4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(pl), FadeIn(mp), FadeIn(dl)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(fs), FadeIn(mn), FadeIn(nl), run_time=1.0)

        # seeds and failed runs
        grid = VGroup()
        for i in range(60):
            r, c = divmod(i, 12)
            sq = Square(side_length=0.42, stroke_width=0, fill_color=GRV if i == 37 else TRU, fill_opacity=0.9)
            sq.move_to([-5.6 + 0.52 * c, 1.6 - 0.52 * r, 0])
            sq.audit_ok = True
            grid.add(sq)
        idx = Text("run 37", font_size=TS, color=GRV).next_to(grid, DOWN, buff=0.35).align_to(grid, LEFT)
        seed = VGroup(Text("seed + run index", font_size=TS, color=WHITE),
                      Text("→ the same run, again", font_size=TS, color=WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        seed.move_to([3.6, 1.2, 0])
        inv = VGroup(Text("investigate every failure:", font_size=TS, color=GRV),
                     Text("which inputs were extreme?", font_size=TS, color=NC),
                     Text("which requirement failed?", font_size=TS, color=NC)).arrange(DOWN, aligned_edge=LEFT,
                                                                                       buff=0.12)
        inv.move_to([3.5, -1.1, 0])
        self.fitw(inv, 6.0)
        replay = ok(arrow2([grid.get_right()[0] + 0.15, grid[37].get_center()[1], 0],
                           seed.get_left() + np.array([-0.15, -0.1, 0]), THR, 5, 0.2))
        txt = ("Keep the seed and every sample. A reused seed regenerates the same random sequence, so any failed run "
               "can be rebuilt from its index. Then investigate every failed run, even if some failures are allowed.")
        with self.S(txt, cite="Hanson & Beard 2010, §4.5, p. 29; §3, p. 19") as t:
            T = self.sent_times(t, txt)
            self.swap([LaggedStart(*[FadeIn(s) for s in grid], lag_ratio=0.01)], keep=[hd], rt=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(idx), Indicate(grid[37], color=GRV, scale_factor=1.6), run_time=1.0)
            self.play(Create(replay), FadeIn(seed), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(inv), run_time=1.0)

        # prediction: uncertainties modelled too small
        x0, x1 = -5.2, 4.4
        er = (0.0, 0.16)

        def X(v):
            return x0 + (v - er[0]) / (er[1] - er[0]) * (x1 - x0)
        ya, yb = 0.75, -1.65
        axa = ok(Line([x0, ya - 0.75, 0], [x1, ya - 0.75, 0], color=NC, stroke_width=4))
        axb = ok(Line([x0, yb - 0.75, 0], [x1, yb - 0.75, 0], color=NC, stroke_width=4))
        lim = VGroup(dashed([X(LIMIT), ya + 0.8, 0], [X(LIMIT), yb - 0.75, 0], GRV, 5))
        liml = MathTex(r"0.1\ \mathrm m", font_size=MS, color=GRV).move_to([X(LIMIT) + 0.9, ya + 1.25, 0])
        la = Text("modelled spread", font_size=TS, color=EST).move_to([-3.6, ya + 1.25, 0])
        lb = Text("true spread", font_size=TS, color=WHITE).move_to([-4.0, yb + 0.95, 0])
        xl = Text("max hover error per run", font_size=TS, color=NC).move_to([0.0, -2.85, 0])
        txt = "Before I show it. What happens if you model the uncertainties too small?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(axa), FadeIn(axb), FadeIn(lim), FadeIn(liml), FadeIn(xl)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        da = VGroup(*[ok(Dot([X(v), ya + 0.5 * j, 0], radius=0.06, color=GRV if v > LIMIT else EST))
                      for v, j in zip(ERR_SMALL, YJIT)])
        db = VGroup(*[ok(Dot([X(v), yb + 0.5 * j, 0], radius=0.06, color=GRV if v > LIMIT else WHITE))
                      for v, j in zip(ERR_TRUE, YJIT)])
        ca = Text(f"{F_SMALL} of 200 fail", font_size=TS, color=TRU).move_to([X(0.148), ya, 0])
        cb = Text(f"{F_TRUE} of 200 fail", font_size=TS, color=GRV).move_to([X(0.148), yb, 0])
        txt = ("Let's simulate a toy case with two hundred runs. With the small spread, every run passes. With the "
               "true spread, some runs fail. Underestimated inputs usually give underestimated outputs.")
        with self.S(txt, cite="Hanson & Beard 2010, §1.5, p. 8") as t:
            T = self.sent_times(t, txt)
            self.at(t, T[1][0])
            self.play(FadeIn(la), LaggedStart(*[FadeIn(d) for d in da], lag_ratio=0.005), run_time=1.4)
            self.play(FadeIn(ca), run_time=0.6)
            self.at(t, T[2][0])
            self.play(FadeIn(lb), LaggedStart(*[FadeIn(d) for d in db], lag_ratio=0.005), run_time=1.4)
            self.play(FadeIn(cb), run_time=0.6)
        key = Text("too small inputs hide the failures", font_size=TX, color=THR).move_to([0, 2.45, 0])
        self.fitw(key, CX1 - CX0 - 0.4)
        with self.S("Model the uncertainties too small, and the campaign hides the failures.", tone="key",
                    cite="Hanson & Beard 2010, §1.5, p. 8; §1.2, p. 5") as t:
            self.play(FadeOut(la), FadeIn(key), run_time=0.8)

    # ==================================================================
    # 4 · How sure are you?
    # ==================================================================
    def ch_sure(self):
        hd = self.heading("4 · How sure are you?")
        # scatter of the pass fraction for n = 40 and n = 400
        x0, x1 = -5.6, 5.6
        fr = (0.80, 1.0)

        def X(v):
            return x0 + (v - fr[0]) / (fr[1] - fr[0]) * (x1 - x0)
        ya, yb, hmax = 0.4, -2.3, 1.5
        axa = ok(Line([x0, ya, 0], [x1 + 0.1, ya, 0], color=NC, stroke_width=4))
        axb = ok(Line([x0, yb, 0], [x1 + 0.1, yb, 0], color=NC, stroke_width=4))
        ka = np.arange(32, 41)
        pa = stats.binom.pmf(ka, 40, P_TRUE)
        kb = np.arange(320, 401)
        pb = stats.binom.pmf(kb, 400, P_TRUE)
        ba = bars(ka / 40, pa / pa.max() * hmax, x0, x1, ya, ya + hmax, fr, (0, hmax), 0.24, EST)
        bb = bars(kb / 400, pb / pb.max() * hmax, x0, x1, yb, yb + hmax, fr, (0, hmax), 0.05, EST)
        ptrue = dashed([X(P_TRUE), yb, 0], [X(P_TRUE), ya + hmax + 0.3, 0], THR, 5)
        ptl = MathTex(r"p = 0.95", font_size=MS, color=THR).move_to([X(P_TRUE) - 1.5, ya + hmax + 0.35, 0])
        na = MathTex(r"n = 40", font_size=MS, color=WHITE).move_to([x0 + 0.9, ya + 1.0, 0])
        nb = MathTex(r"n = 400", font_size=MS, color=WHITE).move_to([x0 + 1.0, yb + 1.0, 0])
        ticks = VGroup()
        for v in (0.8, 0.9, 1.0):
            ticks.add(MathTex(f"{v:.1f}", font_size=MS, color=NC).next_to([X(v), yb, 0], DOWN, buff=0.15))
        txt = ("Your campaign gives k passes in n runs. The fraction k over n only estimates the true pass probability, "
               "p. How much does it scatter? Let's compute it for a true p of ninety five percent.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd), FadeIn(axa), FadeIn(axb), FadeIn(ticks)], rt=0.9)
            self.at(t, T[3][0])
            self.play(Create(ptrue), FadeIn(ptl), run_time=1.0)

        sa = ok(Line([X(SPREAD[40][0]), ya - 0.25, 0], [X(SPREAD[40][1]), ya - 0.25, 0], color=THR, stroke_width=8))
        sb = ok(Line([X(SPREAD[400][0]), yb - 0.25, 0], [X(SPREAD[400][1]), yb - 0.25, 0], color=THR, stroke_width=8))
        txt = ("With forty runs, ninety five percent of all campaigns land between about eighty eight and one hundred percent. With four "
               "hundred runs, it stays between about ninety three and ninety seven.")
        assert round(100 * SPREAD[40][0]) == 88 and round(100 * SPREAD[400][0]) == 93 and round(100 * SPREAD[400][1]) == 97
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(na), LaggedStart(*[GrowFromEdge(b, DOWN) for b in ba], lag_ratio=0.1), run_time=1.4)
            self.play(Create(sa), run_time=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(nb), LaggedStart(*[GrowFromEdge(b, DOWN) for b in bb], lag_ratio=0.01), run_time=1.4)
            self.play(Create(sb), run_time=0.8)

        # Clopper-Pearson lower bound: slide p, watch the tail P(X >= 37)
        px0, px1, py0, py1 = -5.8, 0.9, -2.4, 0.9
        kk = np.arange(24, 41)
        kr = (23.5, 40.5)
        hscale = 0.30
        ax = VGroup(ok(Line([px0, py0, 0], [px1 + 0.1, py0, 0], color=NC, stroke_width=4)))
        k37 = MathTex(r"37", font_size=MS, color=THR).next_to([px0 + (37 - kr[0]) / (kr[1] - kr[0]) * (px1 - px0), py0, 0],
                                                            DOWN, buff=0.15)
        k40 = MathTex(r"40", font_size=MS, color=NC).next_to([px0 + (40 - kr[0]) / (kr[1] - kr[0]) * (px1 - px0), py0, 0],
                                                           DOWN, buff=0.15)
        xlab = Text("passes", font_size=TS, color=NC).move_to([px0 + 1.0, py0 - 0.45, 0])
        pt = ValueTracker(0.70)

        def mk_bars():
            p = pt.get_value()
            h = stats.binom.pmf(kk, 40, p)
            cols = [THR if k >= K1 else EST for k in kk]
            g = VGroup()
            for k, hh, col in zip(kk, h, cols):
                X_ = px0 + (k - kr[0]) / (kr[1] - kr[0]) * (px1 - px0)
                H = max(hh / hscale * (py1 - py0), 0.001)
                r = Rectangle(width=0.3, height=H, stroke_width=0, fill_color=col, fill_opacity=0.9)
                r.move_to([X_, py0 + H / 2, 0])
                r.audit_ok = True
                g.add(r)
            return g
        bb_ = always_redraw(mk_bars)
        eq = MathTex(r"\sum_{j=k}^{n}\binom{n}{j}p_L^{\,j}(1-p_L)^{n-j} = \frac{\alpha}{2}", font_size=MS, color=WHITE)
        eq.move_to([0, 2.15, 0])
        pl_ = VGroup(MathTex(r"p =", font_size=MS, color=WHITE),
                     DecimalNumber(0.70, num_decimal_places=3, font_size=MS, color=WHITE)).arrange(RIGHT, buff=0.2)
        pl_.move_to([3.9, 0.5, 0])
        pl_[1].add_updater(lambda m: m.set_value(pt.get_value()))
        tl_ = VGroup(MathTex(r"P(X \ge 37) =", font_size=MS, color=THR),
                     DecimalNumber(stats.binom.sf(K1 - 1, 40, 0.70), num_decimal_places=3, font_size=MS, color=THR)
                     ).arrange(RIGHT, buff=0.2)
        tl_.move_to([3.9, -0.4, 0])
        tl_[1].add_updater(lambda m: m.set_value(stats.binom.sf(K1 - 1, 40, pt.get_value())))
        tgt = MathTex(r"\text{target } \alpha/2 = 0.025", font_size=MS, color=NC).move_to([3.9, -1.3, 0])
        obs = Text("37 of 40 passed", font_size=TS, color=THR).move_to([3.9, 1.35, 0])
        txt = ("So you state a confidence interval. Say thirty seven of forty runs passed. The Clopper Pearson lower bound "
               "is the p at which seeing thirty seven or more passes has a probability of only alpha over two. Watch "
               "the tail as p slides.")
        with self.S(txt, cite="Thulin 2013, §2.1, p. 3, Eq. (1); Hanson & Beard 2010, App. B.2, p. 60, Eq. (35)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ax), FadeIn(k37), FadeIn(k40), FadeIn(xlab)], keep=[hd], rt=0.9)
            self.at(t, T[1][0])
            self.add(bb_)
            self.play(FadeIn(obs), run_time=0.8)
            self.at(t, T[2][0])
            self.play(Write(eq), run_time=1.6)
            self.play(FadeIn(pl_), FadeIn(tl_), FadeIn(tgt), run_time=0.9)
            self.at(t, T[2][0] + 2.7)
            room = max(2.0, t.remaining - 0.7)
            self.play(pt.animate.set_value(0.92), run_time=0.55 * room, rate_func=smooth)
            self.play(pt.animate.set_value(CP1[0]), run_time=0.45 * room, rate_func=smooth)
        pl_[1].clear_updaters()
        tl_[1].clear_updaters()
        pl_[1].set_value(CP1[0])
        tl_[1].set_value(stats.binom.sf(K1 - 1, 40, CP1[0]))
        assert f"{CP1[0]:.3f}" == "0.796"

        # three intervals for 37 / 40
        ix0, ix1 = -2.6, 5.6
        ir = (0.75, 1.05)

        def IX(v):
            return ix0 + (v - ir[0]) / (ir[1] - ir[0]) * (ix1 - ix0)
        rows_y = [1.0, -0.2, -1.4]
        names = [Text("Clopper–Pearson", font_size=TS, color=WHITE), Text("Wilson", font_size=TS, color=TRU),
                 Text("Wald", font_size=TS, color=GRV)]
        for nm, y in zip(names, rows_y):
            nm.next_to([ix0 - 0.3, y, 0], LEFT, buff=0)
        ivs = [CP1, WI1, WA1]
        cols = [WHITE, TRU, GRV]
        lines = VGroup(*[ok(Line([IX(a), y, 0], [IX(b), y, 0], color=c, stroke_width=10)) for (a, b), y, c in
                         zip(ivs, rows_y, cols)])
        phat = dashed([IX(K1 / N1), 1.6, 0], [IX(K1 / N1), -2.0, 0], THR, 4)
        phl = MathTex(r"\hat p = 37/40", font_size=MS, color=THR).move_to([IX(K1 / N1) - 1.6, 2.1, 0])
        one = ok(Line([IX(1.0), 1.6, 0], [IX(1.0), -2.0, 0], color=NC, stroke_width=5))
        onel = MathTex(r"1", font_size=MS, color=NC).move_to([IX(1.0) + 0.35, 2.1, 0])
        ax2 = ok(Line([IX(0.75), -2.0, 0], [IX(1.05), -2.0, 0], color=NC, stroke_width=4))
        tk = VGroup(*[MathTex(f"{v:.1f}", font_size=MS, color=NC).next_to([IX(v), -2.0, 0], DOWN, buff=0.15)
                      for v in (0.8,)])
        txt = ("The upper bound works the same way, from the other side. This exact interval is conservative. Its "
               "coverage is at least the nominal one, for every possible p value.")
        with self.S(txt, cite="Thulin 2013, §2.1, p. 3, Eq. (2); abstract and §1, pp. 1–2") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(ax2), FadeIn(tk), FadeIn(one), FadeIn(onel), FadeIn(phat), FadeIn(phl)], keep=[hd], rt=1.0)
            self.play(FadeIn(names[0]), Create(lines[0]), run_time=1.2)
            self.at(t, T[1][0])
            self.play(Indicate(lines[0], color=WHITE, scale_factor=1.05), run_time=1.0)

        sq = MathTex(r"\hat p \pm z\sqrt{\hat p(1-\hat p)/n}", font_size=MS, color=GRV).move_to([3.6, -2.7, 0])
        out1 = ok(Dot([IX(WA1[1]), rows_y[2], 0], radius=0.14, color=THR))
        txt = ("The Wilson score interval is usually shorter, and it always stays inside zero to one. The Wald interval, "
               "p hat plus or minus z times a standard error, has erratic coverage. It is not recommended.")
        with self.S(txt, cite="Thulin 2013, §1, p. 2; §2.3, p. 6; O'Neill 2021, §1, p. 4, Thm. 4") as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(names[1]), Create(lines[1]), run_time=1.2)
            self.at(t, T[1][0])
            self.play(FadeIn(names[2]), Create(lines[2]), FadeIn(sq), run_time=1.2)
            self.play(FadeIn(out1, scale=1.5), run_time=0.8)

        # quick check: 40 of 40
        q = Text("40 of 40 passed: what does Wald say?", font_size=TX, color=WHITE).move_to([0, 2.45, 0])
        self.fitw(q, CX1 - CX0 - 0.4)
        txt = "Time for a quick check. Forty runs, forty passes. What does the Wald interval say?"
        with self.S(txt, tone="question") as t:
            self.play(FadeOut(phl), FadeOut(onel), FadeOut(sq), FadeOut(out1), FadeIn(q), run_time=0.9)
        self.wait(QPAUSE)

        ivs2 = [CP2, WI2, WA2]
        lines2 = VGroup()
        for (a, b), y, c in zip(ivs2, rows_y, cols):
            if b - a < 1e-6:
                lines2.add(ok(Dot([IX(a), y, 0], radius=0.16, color=c)))
            else:
                lines2.add(ok(Line([IX(a), y, 0], [IX(b), y, 0], color=c, stroke_width=10)))
        zero = Text("width zero: p = 1 for sure?", font_size=TS, color=GRV).move_to([IX(0.86), rows_y[2] - 0.15, 0])
        phat2 = dashed([IX(1.0), 1.6, 0], [IX(1.0), -2.0, 0], THR, 4)
        txt = ("Its width drops to zero. It claims that p is exactly one. Wilson and Clopper Pearson still give a real "
               "lower bound.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(phat), *[Transform(lines[i], lines2[i]) for i in range(3)], run_time=1.6)
            self.play(FadeIn(zero), run_time=0.8)
            self.at(t, T[2][0])
            self.play(Indicate(lines[0], color=WHITE), Indicate(lines[1], color=TRU), run_time=1.2)
        key = Text("never a pass fraction without its bound", font_size=TX, color=THR).move_to([0, 2.45, 0])
        self.fitw(key, CX1 - CX0 - 0.4)
        with self.S("Never report a pass fraction without its confidence bound.", tone="key",
                    cite="Hanson & Beard 2010, App. B.1, p. 58; Thulin 2013, §2.3, p. 6") as t:
            self.play(FadeOut(q), FadeIn(key), run_time=0.8)

    # ==================================================================
    # 5 · Zero failures
    # ==================================================================
    def ch_zero(self):
        hd = self.heading("5 · Zero failures")
        runs = VGroup(*[ok(Square(side_length=0.5, stroke_width=0, fill_color=TRU, fill_opacity=0.9)) for _ in range(10)]
                      ).arrange(RIGHT, buff=0.15).move_to([-1.6, 1.6, 0])
        dots_ = MathTex(r"\cdots\ n", font_size=MS, color=TRU).next_to(runs, RIGHT, buff=0.3)
        pr = VGroup(MathTex(r"P(\text{all } n \text{ pass}) = R \cdot R \cdots R", font_size=MS, color=WHITE),
                    MathTex(r"= R^{\,n}", font_size=MT, color=THR)).arrange(RIGHT, buff=0.25).move_to([0, 0.2, 0])
        self.fitw(pr, CX1 - CX0 - 0.4)
        ifr = Text("if the true pass probability were only R", font_size=TS, color=NC).move_to([0, -1.0, 0])
        self.fitw(ifr, CX1 - CX0 - 0.4)
        txt = ("The most useful case is zero failures. Suppose the true pass probability were only R. Then the chance "
               "that all n runs pass is R to the n.")
        with self.S(txt, cite="Hanson & Beard 2010, App. B.2, p. 58, Eq. (34); Thulin 2013, §2.1, p. 3, Eq. (1)") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd)], rt=0.8)
            self.play(LaggedStart(*[FadeIn(r, scale=0.6) for r in runs], lag_ratio=0.1), FadeIn(dots_), run_time=1.4)
            self.at(t, T[1][0])
            self.play(FadeIn(ifr), run_time=0.9)
            self.at(t, T[2][0])
            self.play(Write(pr[0]), run_time=1.4)
            self.play(FadeIn(pr[1]), run_time=0.8)

        rule = MathTex(r"R^{\,n} \le 1 - C", font_size=60, color=THR).move_to([0, -2.1, 0])
        box = ok(SurroundingRectangle(rule, color=THR, buff=0.2, stroke_width=5))
        cl = Text("then: p ≥ R, with confidence C", font_size=TS, color=WHITE).next_to(box, UP, buff=0.25)
        txt = ("If that chance is at most one minus C, a clean campaign supports the claim. The true p is "
               "at least R, with confidence C.")
        with self.S(txt, cite="lesson m10 L4 (success run); Thulin 2013, §2.1, p. 4, Eq. (5)") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(ifr), Write(rule), Create(box), run_time=1.6)
            self.at(t, T[1][0])
            self.play(FadeIn(cl), run_time=0.9)

        # prediction
        x0, x1, y0, y1 = -5.6, 5.4, -2.5, 1.9
        nr = (0, 500)

        def P(nn, yy):
            return np.array([x0 + (nn - nr[0]) / (nr[1] - nr[0]) * (x1 - x0), y0 + yy * (y1 - y0), 0])
        ax = plot_box(x0, x1, y0, y1)
        th = dashed(P(0, 0.1), P(500, 0.1), GRV, 5)
        thl = MathTex(r"1 - C = 0.1", font_size=MS, color=GRV).move_to(P(60, 0.1) + 0.45 * UP)
        xl = Text("runs n", font_size=TS, color=NC).move_to([x1 - 0.6, y0 - 0.45, 0])
        q = Text("R = 0.99, C = 0.9: how many clean runs?", font_size=TX, color=WHITE).move_to([0, 2.45, 0])
        self.fitw(q, CX1 - CX0 - 0.4)
        txt = "Before I show it. How many clean runs show ninety nine percent, with ninety percent confidence?"
        with self.S(txt, tone="question") as t:
            self.swap([FadeIn(ax), FadeIn(th), FadeIn(thl), FadeIn(xl), FadeIn(q)], keep=[hd], rt=1.0)
        self.wait(PAUSE)

        nn = np.arange(0, 501)
        c0 = curve(nn, R_EX ** nn, x0, x1, y0, y1, nr, (0, 1), THR, 6)
        c1 = curve(nn, stats.binom.cdf(1, nn, 1 - R_EX), x0, x1, y0, y1, nr, (0, 1), EST, 6)
        d0 = ok(Dot(P(N0, R_EX ** N0), radius=0.12, color=THR))
        d1 = ok(Dot(P(N1F, stats.binom.cdf(1, N1F, 1 - R_EX)), radius=0.12, color=EST))
        l0 = Text(f"0 failures: {N0} runs", font_size=TS, color=THR)
        l1 = Text(f"1 failure: {N1F} runs", font_size=TS, color=EST)
        VGroup(l0, l1).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to([3.5, 0.2, 0])
        lc0 = MathTex(r"0.99^{\,n}", font_size=MS, color=THR).move_to(P(115, 0.5))
        txt = ("Let's plot zero point nine nine to the n. It drops below zero point one at two hundred thirty runs. "
               "Allow one failure, and you need three hundred eighty eight.")
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(Create(c0), FadeIn(lc0), run_time=1.8)
            self.at(t, T[1][0])
            self.play(FadeIn(d0, scale=1.5), FadeIn(l0), run_time=1.0)
            self.at(t, T[2][0])
            self.play(Create(c1), run_time=1.5)
            self.play(FadeIn(d1, scale=1.5), FadeIn(l1), run_time=0.9)
        key = VGroup(Text("plan the campaign size first", font_size=TX, color=THR),
                     Text("exact n: derivation D7", font_size=TS, color=EST)).arrange(DOWN, buff=0.15)
        key.move_to([2.6, 1.55, 0])
        with self.S("Plan the campaign size before you run it. Derivation D seven gives the exact n.", tone="key",
                    cite="lesson m10 L4 (230 and 388 runs)") as t:
            self.play(FadeOut(q), FadeIn(key), run_time=0.8)

    # ==================================================================
    # 6 · From SIL to HIL
    # ==================================================================
    def ch_hil(self):
        hd = self.heading("6 · From SIL to HIL")
        names = ["workstation", "flight-like CPU", "flight avionics", "flight"]
        tags = ["SIL", "PIL", "HIL", ""]
        cols = [EST, WHITE, THR, TRU]
        steps = VGroup()
        for i, (n, tg, c) in enumerate(zip(names, tags, cols)):
            ch = chip(n, c, w=3.6, h=0.8, fs=TS).move_to([-4.4 + 2.95 * i, -2.2 + 1.2 * i, 0])
            steps.add(ch)
        tagm = VGroup(*[Text(tg, font_size=TX, color=c, weight="BOLD").next_to(steps[i], DOWN, buff=0.15)
                        for i, (tg, c) in enumerate(zip(tags, cols)) if tg])
        self.fitw(steps, CX1 - CX0 - 0.2)
        for i in range(3):
            tagm[i].next_to(steps[i], DOWN, buff=0.15)
        txt = ("Ladee tested its flight software on a ladder of test beds. First, models on a workstation. Then "
               "processor in the loop, on flight-like processors. Then hardware in the loop, with development units "
               "of the flight avionics.")
        with self.S(txt, cite="Gundy-Burlet 2013, §V, pp. 4–5") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(hd)], rt=0.8)
            for k in range(3):
                self.at(t, max(0.0, T[k + 1][0] - 0.1))
                self.play(FadeIn(steps[k], shift=0.3 * UP), FadeIn(tagm[k]), run_time=0.9)

        pil = VGroup(Text("PIL: integration, timing,", font_size=TS, color=WHITE),
                     Text("communication delay on control", font_size=TS, color=WHITE)).arrange(DOWN, aligned_edge=LEFT,
                                                                                                buff=0.1)
        hil = VGroup(Text("HIL: integrated performance,", font_size=TS, color=THR),
                     Text("resource use", font_size=TS, color=THR)).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        pil.move_to([-3.2, 2.35, 0])
        hil.move_to([-3.2, 1.2, 0])
        self.fitw(pil, 6.8)
        hil.align_to(pil, LEFT)
        txt = ("Processor in the loop tested software integration, timing, and the effect of communication delay on "
               "control. Hardware in the loop gave definitive answers on integrated performance and resource use.")
        with self.S(txt, cite="Gundy-Burlet 2013, §V, p. 5") as t:
            T = self.sent_times(t, txt)
            self.play(Indicate(steps[1], color=WHITE, scale_factor=1.06), FadeIn(pil), run_time=1.2)
            self.at(t, T[1][0])
            self.play(Indicate(steps[2], color=THR, scale_factor=1.06), FadeIn(hil), run_time=1.2)

        ifc = VGroup(Text("interfaces tested early", font_size=TS, color=TRU),
                     Text("skipped: critical defects", font_size=TS, color=GRV),
                     Text("found only in integration", font_size=TS, color=GRV)).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        ifc.move_to([3.9, -1.9, 0])
        self.fitw(ifc, 5.4)
        txt = ("Ladee also tested the real interfaces early. Where it skipped those tests, critical defects showed up "
               "only in spacecraft integration.")
        with self.S(txt, cite="Gundy-Burlet 2013, §V, p. 5") as t:
            T = self.sent_times(t, txt)
            self.play(FadeOut(pil), FadeOut(hil), FadeIn(ifc[0]), run_time=0.9)
            self.at(t, T[1][0])
            self.play(FadeIn(ifc[1:]), run_time=0.9)

        # the lab's HIL
        fc = chip("flight computer", THR, w=3.8, h=1.5, fs=TS).move_to([-4.0, 0.9, 0])
        fcl = Text("real flight code", font_size=TS, color=WHITE).next_to(fc, DOWN, buff=0.25)
        pc = chip("PC: plant model", EST, w=3.8, h=1.5, fs=TS).move_to([4.0, 0.9, 0])
        a1 = ok(arrow2([2.0, 1.25, 0], [-2.0, 1.25, 0], EST, 6, 0.2))
        a2 = ok(arrow2([-2.0, 0.55, 0], [2.0, 0.55, 0], THR, 6, 0.2))
        l1 = Text("sensor data", font_size=TS, color=EST).move_to([0, 1.75, 0])
        l2 = Text("motor commands", font_size=TS, color=THR).move_to([0, 0.05, 0])
        ser = Text("serial link", font_size=TS, color=NC).move_to([0, -0.6, 0])
        sim = VGroup(Text("still simulated: sensors and air", font_size=TS, color=NC),
                     Text("real aerodynamics: only in flight", font_size=TS, color=TRU)).arrange(DOWN, buff=0.15)
        sim.move_to([0, -2.1, 0])
        self.fitw(sim, CX1 - CX0 - 0.4)
        txt = ("In your lab's HIL, the real flight computer runs the real flight code. A PC simulates the plant, and "
               "sends sensor data over a serial link. The sensors and the air are still simulated. Real aerodynamics "
               "come only in flight.")
        with self.S(txt, cite="course lab setup, lesson m10 L4") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(fc), FadeIn(fcl)], keep=[hd], rt=1.0)
            self.at(t, T[1][0])
            self.play(FadeIn(pc), GrowArrow(a1), FadeIn(l1), FadeIn(ser), run_time=1.2)
            self.play(GrowArrow(a2), FadeIn(l2), run_time=1.0)
            self.at(t, T[2][0])
            self.play(FadeIn(sim[0]), run_time=0.9)
            self.at(t, T[3][0])
            self.play(FadeIn(sim[1]), run_time=0.9)

        same = VGroup(Text("same scenarios, same pass criteria", font_size=TX, color=THR),
                      Text("at every level", font_size=TX, color=THR)).arrange(DOWN, buff=0.12).move_to([0, 0.9, 0])
        self.fitw(same, CX1 - CX0 - 0.4)
        lvl = VGroup(*[chip(n, c, w=2.7, h=0.75, fs=TS) for n, c in zip(["SIL", "PIL", "HIL", "flight"], cols)]
                     ).arrange(RIGHT, buff=0.35).move_to([0, -0.7, 0])
        tay = Text("“Test as you fly, and fly as you test.”", font_size=TS, color=WHITE).move_to([0, -2.1, 0])
        self.fitw(tay, CX1 - CX0 - 0.4)
        txt = ("So run the same scenarios and pass criteria at every level. Then a difference between levels points to "
               "its cause. NASA's handbook quotes a related saying. Test as you fly, and fly as you test.")
        with self.S(txt, cite="course rule, lesson m10 L4; NASA SE Handbook Rev 2, §5.3, p. 108") as t:
            T = self.sent_times(t, txt)
            self.swap([FadeIn(same)], keep=[hd], rt=1.0)
            self.play(LaggedStart(*[FadeIn(c) for c in lvl], lag_ratio=0.3), run_time=1.2)
            self.at(t, T[2][0])
            self.play(FadeIn(tay), run_time=0.9)

        q = Text("passes in SIL, fails in HIL: what changed?", font_size=TX, color=WHITE).move_to([0, 2.45, 0])
        self.fitw(q, CX1 - CX0 - 0.4)
        txt = "Time for a quick check. Your hover test passes in SIL, but it fails in HIL. What changed?"
        with self.S(txt, tone="question") as t:
            self.play(FadeOut(tay), FadeIn(q), Indicate(lvl[2], color=THR, scale_factor=1.08), run_time=1.0)
        self.wait(QPAUSE)

        same_x = VGroup(Text("same: plant model, scenario", font_size=TS, color=NC),
                        Text("new: flight computer, timing, serial link", font_size=TS, color=THR)
                        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([0, -2.1, 0])
        self.fitw(same_x, CX1 - CX0 - 0.4)
        txt = "Not the plant, and not the scenario. The flight computer, its timing and the serial link are new. Look there first."
        with self.S(txt) as t:
            T = self.sent_times(t, txt)
            self.play(FadeIn(same_x[0]), run_time=0.8)
            self.at(t, T[1][0])
            self.play(FadeIn(same_x[1]), run_time=0.8)
        key = Text("a difference between levels points to its cause", font_size=TX, color=THR)
        self.fitw(key, CX1 - CX0 - 0.4)
        key.move_to([0, 2.45, 0])
        with self.S("Keep everything else the same, and a difference between levels points to its cause.",
                    tone="key") as t:
            self.play(FadeOut(q), FadeIn(key), run_time=0.8)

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
        # 1: two questions
        c = mid(0)
        g1 = VGroup(chip("requirements", EST, w=3.5, h=0.65, fs=TS).move_to(c + np.array([0, 0.45, 0])),
                    chip("reality", TRU, w=3.5, h=0.65, fs=TS).move_to(c + np.array([0, -0.45, 0])))
        self.mark_small(g1)
        out.append(VGroup(g1, cap(0, Text("verify · validate", font_size=TS))))
        # 2: matrix with a gap and an orphan
        c = mid(1)
        cells_, dots_, _, _, (mx0, my0) = self.matrix_grid(c, cw=0.55, rh=0.3, labels=False)
        for d in dots_:
            d.scale(0.6)
        gr = ok(Rectangle(width=4 * 0.55, height=0.3, stroke_color=GRV, stroke_width=6).move_to([mx0 + 1.5 * 0.55, my0 - 2 * 0.3, 0]))
        out.append(VGroup(cells_, dots_, gr, cap(1, Text("no gaps, no orphans", font_size=TS))))
        # 3: fan of runs
        c = mid(2)
        g3 = self.hover_runs(c[0] - 1.6, c[0] + 1.6, c[1] - 0.8, c[1] + 0.8, n=14)
        out.append(VGroup(g3, cap(2, Text("honest inputs", font_size=TS))))
        # 4: intervals
        c = mid(3)
        g4 = VGroup(ok(Line(c + np.array([-1.5, 0.45, 0]), c + np.array([1.0, 0.45, 0]), color=WHITE, stroke_width=8)),
                    ok(Line(c + np.array([-1.3, 0.0, 0]), c + np.array([0.7, 0.0, 0]), color=TRU, stroke_width=8)),
                    ok(Dot(c + np.array([1.2, -0.45, 0]), radius=0.12, color=GRV)))
        out.append(VGroup(g4, cap(3, Text("state the bound", font_size=TS))))
        # 5: R^n curve
        c = mid(4)
        nn = np.arange(0, 501)
        x0, x1, y0, y1 = c[0] - 1.6, c[0] + 1.6, c[1] - 0.8, c[1] + 0.8
        g5 = VGroup(curve(nn, R_EX ** nn, x0, x1, y0, y1, (0, 500), (0, 1), THR, 5),
                    dashed([x0, y0 + 0.1 * (y1 - y0), 0], [x1, y0 + 0.1 * (y1 - y0), 0], GRV, 4))
        out.append(VGroup(g5, cap(4, Text("R to the n ≤ 1 − C", font_size=TS))))
        # 6: ladder
        c = mid(5)
        g6 = VGroup(*[ok(RoundedRectangle(width=1.0, height=0.35, corner_radius=0.06, stroke_color=col, stroke_width=4)
                         .move_to(c + np.array([-1.2 + 0.8 * i, -0.6 + 0.4 * i, 0])))
                      for i, col in enumerate([EST, WHITE, THR, TRU])])
        out.append(VGroup(g6, cap(5, Text("same tests", font_size=TS))))
        return out

    def ch_recap(self):
        hd = self.heading("Recap")
        th = self.thumbs()
        with self.S("Here are the six ideas again, one picture each.") as t:
            self.swap([FadeIn(hd)], rt=1.0)
            self.seq(t, [(FadeIn(th[0], scale=0.9), 0.9)])

        txt = ("Verification checks against requirements, and validation against reality. Every requirement needs a test, and "
               "every test needs a requirement. A campaign is only as honest as its inputs. Never report a pass "
               "fraction without its bound. With zero failures, R to the n must be at most one minus C. And run the "
               "same tests at every level, from SIL to flight.")
        with self.S(txt, cite="SE Handbook pp. 116, 152; Hanson & Beard pp. 5, 8; Thulin pp. 3–6; Gundy-Burlet pp. 4–5", tone="key") as t:
            T = self.sent_times(t, txt, "key")
            self.play(Indicate(th[0][0], color=EST, scale_factor=1.05), run_time=0.9)
            for k in range(1, 6):
                self.at(t, max(0.0, T[k][0] - 0.3))
                self.play(FadeIn(th[k], scale=0.9), run_time=0.9)

        self.clear_cite()
        nxt = VGroup(Text("Next: open the lesson notebook", font_size=40, color=EST),
                     Text("six functions, then gnclab check m10.L4", font_size=TX, color=GREY_B),
                     Text("derive D7 and D8 on paper", font_size=TX, color=GREY_B),
                     Text("then the module project: your own campaign", font_size=TX, color=GREY_B)
                     ).arrange(DOWN, buff=0.35).move_to(center_of(CBOX))
        for k in (1, 2, 3):
            self.fitw(nxt[k], CX1 - CX0 - 0.3)
        txt = ("Next, open the lesson notebook. Write the six functions, and run the lesson check. Derive D seven and "
               "D eight on paper. Then the module project waits, your own verification campaign.")
        with self.S(txt) as t:
            self.swap([FadeIn(nxt)], rt=1.2)
        self.play(FadeOut(nxt), run_time=0.5)
