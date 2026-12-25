"""The narrator's pronunciation: what the script says, what the voice reads, and the check of the sounds.

The voice models are not needed here.
"""
import importlib
import os
import sys

import pytest

from gnclab.paths import repo_root

sys.path.insert(0, str(repo_root() / "lectures" / "pipeline"))
if os.environ.get("GNCLAB_LECTURES") != "1":
    pytest.importorskip("manim")                  # the word list of the lectures lives next to the manim code
narrate = importlib.import_module("narrate")
phones = importlib.import_module("phones")


@pytest.mark.parametrize("text, spoken", [
    ("r in B equals A B N times r in N.", "ltrr in ltrB equals ltrA~ ltrB~ ltrN~ times ltrr in ltrN."),
    ("and we call it A B N.", "and we call it~ ltrA~ ltrB~ ltrN."),
    ("P is F P F transpose plus Q.", "ltrP is ltrF~ ltrP~ ltrF transpose plus ltrQ."),
    ("x dot is A x plus B u.", "ltrx dot is ltrA ltrx plus ltrB ltru."),        # the matrix, not the article
    ("A times x. A filter knows.", "ltrA times ltrx. A filter knows."),
    ("In E C I, use Q c and Q d.", "In ltrE ltrC ltrI, use ltrQ ltrc and ltrQ ltrd."),
    ("N A S A has it in use.", "nasa has it in usage_."),
])
def test_symbols_are_marked(text, spoken):
    assert narrate.symbol_breaks(narrate.spoken_text(text)) == spoken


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


def test_small_differences_of_speech_are_free_or_cheap():
    assert phones.compare(phones.wanted("mˈeɪtɹɪks"), "m eɪ t ɹ ə k s".split())[0] < .5
    assert phones.wanted("ɪz ziː") == phones.wanted("ɪ ziː")          # two equal sounds are heard as one
