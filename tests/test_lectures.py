"""Self-tests of the lecture audio pipeline (no rendering, no voice model)."""

import os

import numpy as np
import pytest

# CI's "lectures" job sets GNCLAB_LECTURES=1: there a missing manim is an
# error, so the job cannot pass by skipping every test.
if os.environ.get("GNCLAB_LECTURES") == "1":
    import manim  # noqa: F401
else:
    pytest.importorskip("manim")

from gnclab import audio_audit as aa  # noqa: E402
from gnclab import lecture_anim as la  # noqa: E402

SR = la.SR


def _tone(f, t, amp):
    n = int(t * SR)
    return (amp * np.sin(2 * np.pi * f * np.arange(n) / SR)).astype(np.float32)


def _noise(t, amp, seed=0):
    return (amp * np.random.default_rng(seed).standard_normal(int(t * SR))).astype(np.float32)


def test_detached_final_consonant_is_tightened():
    # vowel, 180 ms of low decay, then an 80 ms "s" burst at the end of a sentence
    x = np.concatenate([_tone(200, 0.6, 0.3), _tone(200, 0.18, 0.004), _noise(0.08, 0.05),
                        np.zeros(int(0.05 * SR), np.float32)])
    y = la.tighten_tail(x)
    assert len(x) - len(y) > int(0.08 * SR)
    pad = np.zeros(int(0.3 * SR), np.float32)
    assert not any("hiccup" in p for p in aa.clip_signal_checks(np.concatenate([pad, y, pad]), SR))


def test_real_pause_is_kept():
    x = np.concatenate([_tone(200, 0.6, 0.3), np.zeros(int(0.3 * SR), np.float32), _noise(0.08, 0.05)])
    assert len(la.tighten_tail(x)) == len(x)


def test_nasal_endings_are_protected():
    assert la.nasal_sibilant_end("tˈɛn tə ðə mˈaɪnəs ˈeɪt ɹˈeɪdiənz.")
    assert la.nasal_sibilant_end("ɪt tˈɜːnz, ænd")
    assert not la.nasal_sibilant_end("hæz tˈuː dʒˈɑːbz.")


def test_hiccup_detector():
    x = np.concatenate([_tone(200, 0.6, 0.3), _tone(200, 0.18, 0.004), _noise(0.08, 0.05)])
    pad = np.zeros(int(0.3 * SR), np.float32)
    assert any("hiccup" in p for p in aa.clip_signal_checks(np.concatenate([pad, x, pad]), SR))
    assert not aa.clip_signal_checks(np.concatenate([pad, _tone(200, 0.6, 0.3) * np.hanning(int(0.6 * SR)), pad]), SR)


def test_fade_removes_edge_steps():
    y = la._fade(_tone(300, 0.2, 0.5) + 0.5)
    assert abs(y[0]) < 1e-6 and abs(y[-1]) < 1e-6


def test_spoken_forms():
    assert "ltrA" in la.speakable("Turn frame N by an angle a about its third axis.")
    assert "ltrA" in la.speakable("the shadow is cosine a.")
    assert "ltrA" not in la.speakable("plus a small term")
    assert "⟦ABN⟧" in la.speakable("the attitude matrix, A B N.")
    assert "axes" in la.LEXICON


def test_audit_normalizer():
    assert aa.normalize("Where does B1. point") == ["where", "does", "b", "#1", "point"]
    assert aa.normalize("0 .87") == aa.normalize("zero point eight seven")
    assert aa.compare("the grey axes", "the gray axes") is None
    assert aa.compare("Only r in B changes.", "R changes.")["diffs"]


def test_hiccup_detector_ignores_short_word_after_pause():
    # "...the claim. A campaign": a short word after a sentence pause, then the next word
    pad = np.zeros(int(0.3 * SR), np.float32)
    x = np.concatenate([_tone(200, 0.6, 0.3), np.zeros(int(0.4 * SR), np.float32), _tone(200, 0.06, 0.3),
                        np.zeros(int(0.14 * SR), np.float32), _tone(200, 0.5, 0.3)])
    assert not any("hiccup" in p for p in aa.clip_signal_checks(np.concatenate([pad, x, pad]), SR))


@pytest.mark.parametrize("ref, heard", [
    # the recogniser writes numbers as digits and units as symbols (2026-12-11 re-render)
    ("seven thousand kilometers", "7,000 km"),
    ("Sixty seven thousand three hundred ten seconds", "67,310 seconds"),
    ("fourteen thousand four hundred and one", "14,401"),
    ("between nineteen hundred and twenty one hundred", "between 1900 and 2100"),
    ("launched in nineteen sixty two", "launched in 1962"),
    ("on the first of January eighteen oh one", "on the 1st of January 1801"),
    ("The twentieth of March, twenty twenty six, at two thirty", "The 20th of March, 2026, at 2.30"),
    ("forty seven thirteen", "4713"),
    ("the epoch J two thousand", "the epoch J2000"),
    ("Julian date two four five one five four five point zero", "Julian date 2451545.0"),
    ("stays zero point six, zero point eight, zero point nine", "stays 0.6, 0.8, 0.9"),
    ("it is over a hundred", "it is over 100"),
    ("seven and a half hours", "7.5 hours"),
    ("ends in point five", "ends in .5"),
    ("with a Q a thousand times too small", "with a Q 1000 times too small"),
    ("a ten times faster loop", "a 10x faster loop"),
    ("below one thousandth", "below 1/1000"),
    ("one minus p", "1-p"),
    ("Nineteen hundreds", "1900s"),
    ("So drop b one's shadows", "So drop B1's shadows"),   # m01 L1: possessive of a digit
    # words that sound the same, and names
    ("Only nu tells you", "Only new tells you"), ("the Allan variance", "the Allen variance"),
    ("Wahba's problem", "Waba's problem"), ("about its axis", "about it's axis"),
    # a final consonant merged into the next word
    ("Greenwich mean sidereal time", "Greenwich means sidereal time"),
    ("r in N stays zero point six", "R in N stay 0.6"), ("I flip the axis", "I flipped the axis"),
])
def test_compare_accepts_written_forms(ref, heard):
    assert aa.compare(ref, heard) is None


@pytest.mark.parametrize("ref, heard", [
    ("seven thousand kilometers", "700 km"), ("nineteen sixty two", "1926"), ("zero point six", "6"),
    ("the route", "the road"), ("smoothed next", "smooth next"), ("osculating", "oscillating"),
    ("two point five", "25"),
])
def test_compare_still_finds_wrong_words(ref, heard):
    assert aa.compare(ref, heard) is not None


def test_audit_word_assignment_tolerates_early_timestamps():
    cues = [(0.0, 1.0, "One two."), (2.0, 3.0, "Quick check.")]
    words = [(0.1, 0.4, " One"), (0.5, 0.9, " two."), (1.6, 1.9, " Quick"), (2.1, 2.5, " check.")]
    owned = aa.words_in_cue(words, cues)
    assert "".join(owned[1]).split() == ["Quick", "check."]


def test_boundary_word_is_moved_to_its_cue(monkeypatch):
    cues = [(0.0, 1.0, "It matters."), (1.5, 2.5, "Take the telescope.")]
    words = [(0.1, 0.5, " It"), (0.5, 0.9, " matters."), (1.0, 1.3, " Take"), (1.6, 1.9, " the"), (1.9, 2.4, " telescope.")]
    monkeypatch.setattr(aa, "_model", lambda d: None)
    monkeypatch.setattr(aa, "_transcribe", lambda m, x, prompt=None: words)
    monkeypatch.setattr(aa, "load_audio", lambda p, r: np.zeros(16000 * 3, np.float32))
    assert aa.speech_check(None, cues, None) == []


def test_qwen_text_is_plain_spelling():
    t = la.qwen_text(la.speakable("So r B equals A B N times r N, see M&C."))
    assert "ltr" not in t and "⟦" not in t and "⟧" not in t
    assert "Markley and Crassidis" in t
    assert la.qwen_text(la.speakable("The cosine of angle a.")) == "The cosine of angle A."


def test_trim_silence_keeps_margins():
    x = np.concatenate([np.zeros(int(0.5 * SR), np.float32), _tone(200, 0.4, 0.3),
                        np.zeros(int(0.7 * SR), np.float32)])
    y = la.trim_silence(x)
    assert 0.4 * SR < len(y) < 0.6 * SR
    assert la.trim_silence(np.zeros(SR, np.float32)).size == 0


def test_symbol_starting_with_a_is_one_token():
    assert aa.normalize("A K F equals A K H") == aa.normalize("AKF equals AKH")
    assert aa.normalize("a vector") == ["a", "vector"]


def test_phonon_text():
    t = la.phonon_text(la.speakable("The cosine of angle a. Which change, r in N, or r in B, of A B N?"))
    assert t == "The co-sine of angle A. Which change, R in N, or R in B, of matrix A, B N?"
    t = la.phonon_text(la.speakable("The attitude matrix, A B N, maps r in N."))
    assert t == "The attitude matrix, A, B N, maps R in N."
    t = la.phonon_text(la.speakable("A K F equals A K H times A H G."))
    assert t == "Matrix A, K F equals matrix A, K H times A, H G."


def test_audit_expects_matrix_word(monkeypatch):
    monkeypatch.setattr(la, "BACKEND", "phonon")
    assert aa.compare("Each row of A B N is a body axis.", "Each row of matrix A, B, N is a body axis.") is None
    ref = la.phonon_text(la.speakable("Each row of A B N is a body axis."), respell=False)
    assert aa.compare(ref, "Each row of matrix ABN is a body axis.") is None   # the take check


def test_compare_uses_spoken_forms():
    assert aa.compare("Use atan2 here.", "Use two argument arc tangent here.") is None


def test_take_reference_keeps_acronyms_and_expands_symbols():
    from gnclab.lecture_anim import phonon_symbols_plain, speakable, take_reference
    # spelled acronyms are compared as written, not as matrix symbols
    assert phonon_symbols_plain(take_reference(speakable("The TLE comes from ESA."))) == "The TLE comes from ESA."
    # symbols are compared in the spoken "matrix A, B N" form
    assert phonon_symbols_plain(take_reference(speakable("We rotate with A B N."))) == "We rotate with matrix A, B N."


# ---- AUD-53: the layout check and timing helpers live in one place ----------
# Reads the lecture scripts as text (ast): importing them runs their numeric
# asserts, which belong to the render, not to this test.

def test_lecture_scripts_do_not_copy_the_shared_helpers():
    import ast
    import inspect
    import textwrap
    from pathlib import Path

    shared = {name: ast.dump(ast.parse(textwrap.dedent(inspect.getsource(fn))).body[0])
              for name, fn in vars(la.LectureTools).items() if inspect.isfunction(fn)}
    assert {"play", "wait", "swap", "seq", "sent_times", "_layout_check"} <= set(shared)
    root = Path(__file__).resolve().parents[1]
    users = 0
    for path in sorted(root.glob("lectures/m*/L*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Lecture")
        bases = [b.id for b in cls.bases if isinstance(b, ast.Name)]
        if not {"LectureTools", "ScriptedLecture"} & set(bases):   # ScriptedLecture is a LectureTools
            # m03 L2 and L4 have their own play() (they freeze live groups while
            # they fade), so they keep their own copies of the helpers.
            assert path.stem in {"L2_orbital_elements", "L4_frames_and_time"}, path.name
            continue
        users += 1
        if "ScriptedLecture" not in bases:                        # the kit holds the grid of a scripted lecture
            assigned = {t.id for n in tree.body if isinstance(n, ast.Assign) for t in n.targets
                        if isinstance(t, ast.Name)}
            assigned |= {e.id for n in tree.body if isinstance(n, ast.Assign) for t in n.targets
                         if isinstance(t, ast.Tuple) for e in t.elts if isinstance(e, ast.Name)}
            assert {"HEAD_Y0", "HEAD_Y1", "CX0", "CX1", "CY0", "CY1"} <= assigned, path.name
            attrs = {n.target.id for n in cls.body if isinstance(n, ast.AnnAssign)}
            assert {"_headings", "_small"} <= attrs, path.name
        for m in cls.body:
            if isinstance(m, ast.FunctionDef) and m.name in shared:
                assert ast.dump(m) != shared[m.name], (
                    f"{path.name}: {m.name} is a copy of LectureTools.{m.name}")
    assert users >= 40


def test_layout_grid_reads_the_lecture_module():
    import sys
    import types
    mod = types.ModuleType("lecture_grid_test")
    mod.HEAD_Y0, mod.HEAD_Y1, mod.CX0, mod.CX1, mod.CY0, mod.CY1 = 3.0, 3.75, -6.6, 6.6, -3.1, 2.8
    sys.modules[mod.__name__] = mod
    cls = type("Lecture", (la.LectureTools,), {"__module__": mod.__name__})
    assert la._layout_grid(object.__new__(cls)) == (3.0, 3.75, -6.6, 6.6, -3.1, 2.8)


# ---- m06 L1: the finite-difference chapter must not depend on the platform's libm ----
# The best central-difference step ("about two millimeters") sits where the
# rounding error of h(x) meets the truncation error. Rounding error is noise at
# the last bit of hypot/arctan2, and those last bits differ between C libraries
# (glibc versions, Windows). Before the fix, one-ulp changes moved the best step
# to 3-6 mm and the script's numeric self-check stopped the render.

def _last_bit_changed(fn):
    """fn with its result moved one ulp up for about half of the inputs (pure function)."""
    def wrapped(a, b):
        r = fn(a, b)
        bits = (np.asarray(a, np.float64).view(np.uint64) ^ (np.asarray(b, np.float64).view(np.uint64) >> 1))
        return np.where((bits >> np.uint64(5)) & np.uint64(1), np.nextafter(r, np.inf), r)[()]
    return wrapped


def test_m06_ekf_step_curve_is_the_same_with_another_libm(monkeypatch):
    import importlib.util
    from pathlib import Path

    path = Path(__file__).resolve().parents[1] / "lectures" / "m06" / "L1_ekf.py"

    def load(name):
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)   # runs the script's numeric self-checks
        return mod

    ref = load("m06_l1_ekf_ref")
    with monkeypatch.context() as m:
        m.setattr(np, "hypot", _last_bit_changed(np.hypot))
        m.setattr(np, "arctan2", _last_bit_changed(np.arctan2))
        other = load("m06_l1_ekf_other_libm")
    assert other.I_BEST == ref.I_BEST
    np.testing.assert_array_equal(other.ERR_C, ref.ERR_C)
    np.testing.assert_array_equal(other.ERR_F, ref.ERR_F)


def test_citation_sits_top_right_clear_of_heading_and_controls():
    """VIS-14: players draw their controls over the bottom of the frame, so the
    citation goes to the top right, above the heading, and the visual audit
    reports text that touches it."""
    from manim import UP, Text
    from gnclab.visual_audit import cite_overlaps

    class Scene:
        _cite_mob = None

        def __init__(self):
            self.mobjects = []

        def add(self, m):
            self.mobjects.append(m)

        def remove(self, m):
            self.mobjects.remove(m)

    sc = Scene()
    la._LectureMixin._show_cite.__get__(sc)("Vallado §1.3, p. 23, Eq. (1-14); §1.3.2, p. 24, Eq. (1-15); "
                                            "§1.3.3, p. 27, Eq. (1-21); §1.3.5, p. 30, Eq. (1-26)")
    cite = sc._cite_mob
    assert cite.get_bottom()[1] > 3.65 and cite.get_right()[0] > 6.5     # top right, not bottom right
    head = Text("4 · A heading as long as any lecture has", font_size=38, weight="BOLD").to_edge(UP, buff=0.4)
    assert cite.get_bottom()[1] - head.get_top()[1] > 0.08                # clear gap above the heading
    sc.mobjects = [cite, head]
    assert cite_overlaps(sc, (cite,)) == []
    sc.mobjects = [cite, Text("too high", font_size=38).move_to([3.0, 3.8, 0])]
    assert cite_overlaps(sc, (cite,))
