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
    assert aa.normalize("Where does B1. point") == ["where", "does", "b", "one", "point"]
    assert aa.normalize("0 .87") == aa.normalize("zero point eight seven")
    assert aa.compare("the grey axes", "the gray axes") is None
    assert aa.compare("Only r in B changes.", "R changes.")["diffs"]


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
