"""Test how Phonon says a word, and whether Whisper hears it as written.

Usage: python respell_test.py "Sentence one with {w}.|Sentence two with {w}." Word Respelling1 ...
Each candidate is spoken in every sentence with seeds 1-3 and transcribed
(faster-whisper small.en). Accept a respelling only if it is heard as the
written word in 6 of 6 takes and does not change other words.
"""
import os
import sys
import tempfile

import soundfile as sf

REPO = "/home/user/adcs-gnc-self-study"
sys.path.insert(0, REPO)
from gnclab.lecture_anim import PhononVoice  # noqa: E402
from faster_whisper import WhisperModel  # noqa: E402

v = PhononVoice()
m = WhisperModel("small.en", device="cpu", compute_type="int8", download_root=f"{REPO}/lectures/build/whisper")
wav = os.path.join(tempfile.mkdtemp(), "t.wav")
for c in sys.argv[2:]:
    out = []
    for s in sys.argv[1].split("|"):
        for seed in (1, 2, 3):
            sf.write(wav, v.synth(s.format(w=c), seed), 24000)
            r, _ = m.transcribe(wav, beam_size=5)
            out.append(" ".join(x.text for x in r).strip())
    print(c, "->", " | ".join(out), flush=True)
