"""The narrator's pronunciation: what the script says, what the voice reads, and the check of the sounds.

The voice models are not needed here.
"""
import importlib
import os
import sys

import numpy as np
import pytest

from gnclab.paths import repo_root

sys.path.insert(0, str(repo_root() / "lectures" / "pipeline"))
if os.environ.get("GNCLAB_LECTURES") != "1":
    pytest.importorskip("manim")                  # the word list of the lectures lives next to the manim code
narrate = importlib.import_module("narrate")
phones = importlib.import_module("phones")


@pytest.mark.parametrize("text, marked, written", [
    ("r in B equals A B N times r in N.", "ltrr in ltrB equals ltrA ltrB ltrN times ltrr in ltrN.",
     "R in B equals A-B-N times R in N."),
    ("P is F P F transpose plus Q.", "ltrP is ltrF ltrP ltrF transpose plus ltrQ.", "P is F-P-F transpose plus Q."),
    ("x dot is A x plus B u.", "ltrx dot is ltrA ltrx plus ltrB ltru.", "X dot is A-X plus B-U."),   # the matrix, not the article
    ("A times x. A filter knows.", "ltrA times ltrx. A filter knows.", "A times X. A filter knows."),
    ("The partner is at a times sine E, with the size a. Mass times a squared distance.",
     "The partner is at ltrA times sine ltrE, with the size ltrA. Mass times a squared distance.",
     "The partner is at A times sine E, with the size A. Mass times a squared distance."),
    ("A plus and a minus. Y is a plus b.", "A plus and a minus. ltrY is ltrA plus ltrb.", "A plus and a minus. Y is A plus B."),
    ("N A S A has the T L Es in use.", "nasa has the ltrT ltrL Es in usage_.", "NASA has the TLEs in use."),
])
def test_symbols_are_marked(text, marked, written):
    assert narrate.spoken_text(text) == marked            # for the check of the sounds
    assert narrate.written(text) == written               # for the voice


def test_every_round_writes_symbols_in_its_own_way():
    assert [narrate.written("we call it A B N, and x.", s) for s in narrate.SPELL] == [
        "We call it A-B-N, and X.", "We call it A B N, and x.", "We call it A.B.N., and X."]


def test_difficult_words_get_a_spelling_that_the_voice_reads_well():
    assert narrate.written("Molniya's axes") == "Mohl-nee-ya's axeez"
    assert "quaternion" in narrate.written("the quaternion", "plain")             # another round, another way
    assert "quaternion" in narrate.reference("The quaternion")                     # the listener's text stays
    assert narrate.reference("Earth centred, the centre") == "Earth centered, the center"


def test_a_passage_is_cut_in_the_pauses():
    """The times of the sounds are only close, so the cut goes to the pause next to them."""
    sr, rng = narrate.SR, np.random.default_rng(0)
    a = 0.1 * rng.standard_normal(4 * sr).astype(np.float32)
    a[int(1.9 * sr):int(2.4 * sr)] = 0
    want = [phones.wanted("wˈʌn"), phones.wanted("tˈuː")]
    first, second, end = narrate.cuts(a, want, [("w", 0.1), ("ə", 0.9), ("n", 1.95), ("t", 2.0), ("u", 3.0)])
    assert first == 0 and end == len(a) and abs(second / sr - 2.15) < 0.02


def test_no_symbol_is_left_to_the_dictionary():
    """In every script, single letters go through the letter table (except the words "a" and "I")."""
    import re
    for f in sorted((repo_root() / "lectures").glob("m*/*.script.md")):
        for b in narrate.load_script(f).blocks:
            left = re.findall(r"(?<![\w'])[b-hj-zB-HJ-Z](?![\w'])", narrate.spoken_text(b.text))
            assert not left, (f.name, b.id, left)


def test_wrong_sounds_cost():
    want = phones.wanted("iːkwəlz {ˈeɪ} {bˈiː} {ˈɛn} tˈaɪmz")
    right = "i k w ə l z eɪ b i ɛ n t aɪ m z".split()
    assert phones.compare(want, right) == (0.0, [])
    cost, errors = phones.compare(want, "i k w ə l z eɪ b i æ n d t aɪ m z".split())       # "A B and times"
    assert cost > narrate.SOUNDS and "->d*" in errors
    cost, errors = phones.compare(want, "i k w ə l z eɪ d i ɛ n t aɪ m z".split())         # "A D N"
    assert cost == 2 and errors == ["b>d*"]


def test_a_lost_not_is_a_problem():
    want = phones.wanted(narrate.STRICT.sub(r"{\1}", "juː kˈænt sˈiː ɪt"))
    assert "t>-*" in phones.compare(want, "j u k æ n s i ɪ t".split())[1]
    assert narrate.STRICT.sub("", "nˈɑːtɪkəl") == "nˈɑːtɪkəl"             # "nautical" is another word


def test_errors_are_not_arrows():
    def cost(ipa, heard):
        return phones.compare(phones.wanted(narrate.STRICT.sub(r"{\1}", ipa)), heard.split())[0]
    assert cost("ðɪ ˈɛɹɚz ɑːɹ", "ð i ɛ ɹ ɚ z ɑ ɹ") < .5
    assert cost("ðɪ ˈɛɹɚz ɑːɹ", "ð i ɛ ɹ oʊ z ɑ ɹ") > narrate.SOUNDS
    assert cost("ɐ smˈɔːl tˈɜːn", "ə s m ɑ l t ɚ n") < .5
    assert cost("ɐ smˈɔːl tˈɜːn", "ə s m ɑ l t ɚ m") > .5
    assert cost("wˈʌn θˈaʊzəndθ", "w ə n θ aʊ z ə n d θ") < .5
    assert cost("wˈʌn θˈaʊzəndθ", "w ə n θ aʊ z ə n d") > narrate.SOUNDS          # "one thousand"
    assert cost("ðə kˈɑːlmən fˈɪltɚ", "ð ə k ɑ m ə n f ɪ l t ɚ") > narrate.SOUNDS


def test_an_incarnation_is_not_an_inclination():
    want = phones.wanted(narrate.STRICT.sub(r"{\1}", "ðə ˌɪnklɪnˈeɪʃən"))
    assert phones.compare(want, "ð ə ɪ n k l ɪ n eɪ ʃ ə n".split()) == (0, [])
    assert phones.compare(want, "ð ə ɪ n k ɑ n eɪ ʃ ə n".split())[0] > narrate.SOUNDS
    assert phones.compare(phones.wanted(narrate.STRICT.sub(r"{\1}", "ðə nˈoʊd")), "ð ə n oʊ t".split())[0] > narrate.SOUNDS


def test_small_differences_of_speech_are_free_or_cheap():
    assert phones.compare(phones.wanted("mˈeɪtɹɪks"), "m eɪ t ɹ ə k s".split())[0] < .5
    assert phones.compare(phones.wanted("dɪɹˈɛkʃən"), "d aɪ ɹ ɛ k ʃ ə n".split())[0] < .5      # both are right
    assert [p for p, _ in phones.wanted("ˈɔɪlɚ ɹˈuːts")] == "ɔɪ l ɚ u t s".split()
    assert phones.wanted("ɪz ziː") == phones.wanted("ɪ ziː")          # two equal sounds are heard as one
