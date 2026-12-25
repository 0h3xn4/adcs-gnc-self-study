"""Animated, narrated lectures with Manim + Kokoro TTS.

A lecture is a Python file ``lectures/mNN/LN_<slug>.py`` with one class
``Lecture(LectureScene)``. Narration drives the timing::

    class Lecture(LectureScene):
        lecture_id = "m01.L1"
        title = "Frames and direction cosine matrices"

        def construct(self):
            self.title_card()
            with self.say("Every element is the cosine of an angle.",
                          cite="M&C §2.4, p. 25") as t:
                self.play(Write(formula), run_time=t.remaining)

``say`` synthesizes the sentence(s), starts the audio at the current scene
time, shows the citation in the corner, and on exit waits until the audio
has finished. ``t.remaining`` is the time left in the clip, so animations
can fill it. Subtitles (WebVTT) and the list of citations are written next
to the video.

Every ``say`` that states a fact must carry ``cite=`` (a source location
that was actually read; see docs/sources-policy.md). Pure transitions,
questions to the viewer and descriptions of what is on screen may omit it.

Render (maintainers)::

    python -m gnclab.lecture_anim lectures/m01/L1_frames_and_dcms.py --out ../gnclab-lectures
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import wave
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from manim import (DOWN, LEFT, RIGHT, UP, UL, UR, BLUE_B, GREY_B, WHITE, YELLOW, FadeIn, FadeOut,
                   MarkupText, Mobject, MovingCameraScene, Text, ThreeDScene, VGroup, VMobject,
                   Write, config)
from manim.animation.animation import prepare_animation

from gnclab.paths import repo_root
from gnclab.visual_audit import VisualAuditMixin

BG = "#0b1a2e"
ACCENT = "#58c4dd"
VOICE = "am_michael"            # "Voice 2", chosen by the learner
SPEED = 1.0
SR = 24000
SENTENCE_PAUSE = 0.42           # s between sentences inside one say()
QUESTION_PAUSE = 0.65           # s after a sentence that ends with "?"
GAP = 0.55                      # s of silence after each say() clip

# Tones mark inflection points, as a human speaker would: slower, framed by
# pauses, and with a slightly different timbre (a blend with a second voice).
TONES = {
    "normal":   {"speed": 1.00, "pre": 0.0,  "post": 0.0, "blend": None,
                 "instruct": "Calm, clear and warm lecture narration, moderate pace."},
    "key":      {"speed": 0.90, "pre": 0.45, "post": 0.35, "blend": ("am_fenrir", 0.25),
                 "instruct": "Slower and emphatic, as a key takeaway."},
    "plain":    {"speed": 0.95, "pre": 0.25, "post": 0.2, "blend": ("am_puck", 0.15),
                 "instruct": "Relaxed and friendly, explaining in plain everyday words, moderate pace."},
    "question": {"speed": 0.86, "pre": 0.2,  "post": 0.6, "blend": None,
                 "instruct": "Curious, questioning tone, a little slower, stress the question word."},
}
# speed/blend steer Kokoro; instruct steers Qwen3-TTS (natural-language delivery control).

# Voice backend: "phonon" (default, learner's choice in the blind test of 2026-12-07: Phonon 31M,
# voice Preston), "qwen" (Qwen3-TTS) or "kokoro".
BACKEND = os.environ.get("GNCLAB_TTS", "phonon")
PHONON_VOICE = os.environ.get("GNCLAB_PHONON_VOICE", "Preston")   # runner-up: "Edwin" (British)
# Seeds tried per say() block until one is clean (else the best one is kept). Was 6:
# in the 2026-12-11 re-render, 35 blocks had a detached sound ("hiccup") in all six.
# Seeds are tried in order, so a block that was clean keeps its audio.
PHONON_TAKES = 20
QWEN_MODEL = os.environ.get("GNCLAB_QWEN_MODEL", "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice")
QWEN_SPEAKER = "ryan"
QWEN_TAKES = 4                  # seeds tried per sentence before the best one is kept

# Words the default phonemizer gets wrong. Values are IPA as used by Kokoro.
LEXICON = {
    "quaternion": "kwətˈɜːɹniən", "quaternions": "kwətˈɜːɹniənz",
    "kinematics": "kˌɪnəmˈæɾɪks", "kinematic": "kˌɪnəmˈæɾɪk",
    "Jacobian": "dʒəkˈoʊbiən", "Jacobians": "dʒəkˈoʊbiənz", "covariance": "koʊvˈɛɹiəns",
    "Lyapunov": "ljəpˈuːnɑːf", "Stumpff": "ʃtˈʊmpf", "Cholesky": "ʃəlˈɛski",
    "Runge": "ɹˈʊŋə", "Kutta": "kˈʊtɑː", "Bode": "bˈoʊdi", "Crassidis": "kɹəsˈiːdɪs",
    "Shepperd": "ʃˈɛpɚd", "Rodrigues": "ɹoʊdɹˈiːɡɛs", "Euler": "ˈɔɪlɚ",
    "eigenvector": "ˈaɪɡənvˌɛktɚ", "eigenvectors": "ˈaɪɡənvˌɛktɚz",
    "eigenvalue": "ˈaɪɡənvˌæljuː", "eigenvalues": "ˈaɪɡənvˌæljuːz",
    "Greenwich": "ɡɹˈɛnɪtʃ", "sidereal": "saɪdˈɪɹiəl",
    # names (reviewed against the course's word list)
    "Agresti": "ɐɡɹˈɛsti", "Dzhanibekov": "dʒˌænɪbˈɛkɔf", "Eigen": "ˈaɪɡən", "Encke": "ˈɛŋkə",
    "Fehse": "fˈeɪzə", "Hempel": "hˈɛmpəl", "Heun": "hˈɔɪn", "Holzmann": "hˈoʊltsmən",
    "Jacchia": "jˈɑːkiə", "Julier": "dʒˈuːliɚ", "Kirubarajan": "kˌɪɹuːbəɹˈɑːdʒən", "Kozai": "koʊzˈaɪ",
    "Mahony": "mˈɑːhəni", "Merwe": "mˈɛɹvə", "Naeini": "nɑːˈiːni", "Pflimlin": "pflˈɪmlɪn",
    "Pontryagin": "pɑːntɹiˈɑːɡɪn", "Rauch": "ɹˈaʊk", "Sanfelice": "sɑːnfɛlˈiːtʃɛ", "Schaub": "ʃˈaʊb",
    "Schutz": "ʃˈʊts", "Shalom": "ʃɑːlˈoʊm", "Tschauner": "tʃˈaʊnɚ", "Vandenberghe": "vˌændənbˈɜːɡ",
    "Molniya": "mˈoʊlnijə", "Kourou": "kuːɹˈuː",
    # technical terms
    "axes": "ˈæksiːz",   # plural of axis; the default sounds like "axis"
    "apoapsis": "ˌæpoʊˈæpsɪs", "apsides": "ˈæpsɪdiːz", "ephemerides": "ˌɛfəmˈɛɹɪdiːz",
}
# Written forms that should be spoken differently (applied before phonemizing).
SPOKEN = {
    "M&C": "Markley and Crassidis", "e.g.": "for example", "i.e.": "that is", "vs.": "versus",
    "RK4": "RK four", "J2": "J two", "SGP4": "SGP four", "6-DOF": "six DOF", "3-DOF": "three DOF",
    "1-DOF": "one DOF", "§": "section ",
    "atan2": "two-argument arc tangent", "arccos": "arc cosine", "arcsin": "arc sine",
    "arctan": "arc tangent", "acos": "arc cosine", "asin": "arc sine", "atan": "arc tangent",
    "sinh": "hyperbolic sine", "cosh": "hyperbolic cosine", "tanh": "hyperbolic tangent",
}
_ACRONYM = re.compile(r"\b([A-Z]{2,5})(s?)\b")
# Spelled-out letters: placeholder words "ltrA" … "ltrZ", pronounced via LEXICON.
_LETTER = {c: f"ltr{c}" for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}
LEXICON.update({f"ltr{c}": ipa for c, ipa in zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", [
    "ˈeɪ", "bˈiː", "sˈiː", "dˈiː", "ˈiː", "ˈɛf", "dʒˈiː", "ˈeɪtʃ", "ˈaɪ", "dʒˈeɪ", "kˈeɪ", "ˈɛl", "ˈɛm",
    "ˈɛn", "ˈoʊ", "pˈiː", "kjˈuː", "ˈɑːɹ", "ˈɛs", "tˈiː", "jˈuː", "vˈiː", "dˈʌbəljuː", "ˈɛks", "wˈaɪ", "zˈiː"])})
_KEEP = {"NASA", "I", "A", "OK", "LIDAR"}


def speakable(text: str) -> str:
    for k, v in sorted(SPOKEN.items(), key=lambda kv: -len(kv[0])):
        if k[0].isalnum() and k[-1].isalnum():
            text = re.sub(rf"(?<![\w-]){re.escape(k)}(?![\w-])", v, text)
        else:
            text = text.replace(k, v)

    def spell(m):
        w, pl = m.group(1), m.group(2)
        return m.group(0) if w in _KEEP else " ".join(_LETTER[c] for c in w) + ("s" if pl else "")

    # Two or more single capital letters in a row ("A B N") are a symbol with
    # subscripts. They become a marker that Voice.wav() speaks in the
    # learner-chosen way (first letter as its own word, subscripts softer).
    text = _ACRONYM.sub(spell, text)   # multi-letter acronyms first ("DCM" -> letters)
    # A lone "a" after a math word is a symbol ("cosine a"), not the article
    # (the voice would say "uh", and "an angle a about" sounds like "an angle about").
    text = re.sub(r"\b(angle|cosine|sine|tangent)\s+a\b", r"\1 ltrA", text)
    if re.search(r"\b[A-Z], [A-Z](?: [A-Z])*\b", text):   # already in the spoken form
        return text
    return re.sub(r"\b[A-Z](?:\s+[A-Z]\b)+", lambda m: "⟦" + "".join(m.group(0).split()) + "⟧", text)


SYMBOL_GAPS = (0.08, 0.06, 0.08)   # s: before the symbol, between main letter and subscripts, after


def _letter_ipa(c: str, stress: str) -> str:
    ipa = LEXICON[f"ltr{c}"]
    return ipa.replace("ˈ", stress)


_WH = {"where", "what", "why", "how", "which", "when", "who", "whose", "whom"}
_AUX = {"does", "do", "did", "is", "are", "was", "were", "can", "could", "would", "should", "will", "has", "have"}


def question_stress(sentence: str, phonemes: str) -> str:
    """Learner-chosen prosody: in a wh-question, the question word carries the
    main stress and a helper verb right after it is unstressed."""
    words = sentence.strip().split()
    toks = phonemes.split(" ")
    if not sentence.rstrip().endswith("?") or len(words) < 2 or len(toks) < 2:
        return phonemes
    if words[0].lower().strip(",") not in _WH:
        return phonemes
    first = toks[0].replace("ˌ", "")
    if "ˈ" not in first:   # the stress mark stands before the first vowel (espeak style)
        i = next((k for k, c in enumerate(first) if c in "aeiouæɑɐɒɔəɛɜɪʊʌɚɝᵻ"), 0)
        first = first[:i] + "ˈ" + first[i:]
    toks[0] = first
    if words[1].lower().strip(",") in _AUX:
        toks[1] = toks[1].replace("ˈ", "").replace("ˌ", "")
    return " ".join(toks)


def narration_warnings(text: str) -> list[str]:
    """Script style problems that make the voice sound unnatural."""
    out = []
    if re.search(r"[:;]", text):
        out.append("colon/semicolon chains clauses; split into sentences")
    if re.search(r"\b(Honestly|Well|So|Now|Okay|Right)[,.!]?\s*$", text.split(".")[0] if "." in text else text):
        out.append("lone interjection")
    if re.search(r"\b(your turn|guess|predict|think)\b[^?]*\.$", text, re.I):
        out.append("prompt to the viewer should be a question ending with '?'")
    return out


FADE = 0.006        # s: fade-in/out at every synthesized segment (no clicks at splices)
PEAK = 0.89         # max sample level of a clip (-1 dBFS; leaves room for the AAC encoder)


def _frames_db(a: np.ndarray, w: int) -> np.ndarray:
    n = len(a) // w
    return 20 * np.log10(np.sqrt(np.mean(a[:n * w].reshape(n, w) ** 2, axis=1)) + 1e-9)


def tighten_tail(a: np.ndarray, sr: int = SR, keep: int = 6) -> np.ndarray:
    """Kokoro often leaves 100-200 ms of low sound before a final consonant
    burst at the end of a sentence or clause ("jobs.", "hours,"): the final s
    or t then sounds detached, like a hiccup ("job... s").

    Shorten such a stretch, but gently: only the part below -45 dB is touched
    (a nasal or voiced decay above that belongs to the word), and `keep`
    frames of 10 ms of it remain, so a fading "n" ("radians") keeps its cue.
    Real pauses (median below -58 dB) and longer bursts are not touched."""
    w = int(0.01 * sr)
    db = _frames_db(a, w)
    n = len(db)
    loud = db > -38
    cuts = []
    k = n - 1
    while k > 0:
        if not loud[k]:
            k -= 1
            continue
        end = k                                   # last frame of a burst
        while k > 0 and loud[k - 1]:
            k -= 1
        start = k                                 # first frame of the burst
        after = loud[end + 1:end + 9]             # no more speech right after the burst
        q = start
        while q > 0 and db[q - 1] <= -38 and start - q < 30:
            q -= 1
        low = np.flatnonzero(db[q:start] < -45) + q
        if (end - start + 1 <= 10 and len(low) > keep + 2 and q > 0 and loud[q - 1] and not after.any()
                and np.median(db[low[0]:low[-1] + 1]) > -58):
            a0 = low[0] + keep // 2
            b0 = low[-1] + 1 - (keep - keep // 2)
            if b0 - a0 >= 2:
                cuts.append((a0, b0))
        k = q - 1 if q < start else start - 1
    if not cuts:
        return a
    x = int(0.004 * sr)
    ramp = np.linspace(0, 1, x, dtype=np.float32)
    out = a
    for fa, fb in cuts:                           # from the end: earlier indices stay valid
        ca, cb = fa * w, fb * w
        joined = out[ca - x:ca] * (1 - ramp) + out[cb:cb + x] * ramp
        out = np.concatenate([out[:ca - x], joined, out[cb + x:]])
    return out


def nasal_sibilant_end(ph: str) -> bool:
    """True if a word before a pause ends in a nasal plus s/z ("radians,",
    "turns."). There the low stretch is the fading nasal, which carries the
    word: shortening it turns "radians" into "radius". Such segments are
    left as synthesized."""
    return bool(re.search(r"[nmŋ]ː?[zs](?:[.,!?;:]|$)", ph.strip()))


def _fade(a: np.ndarray, sr: int = SR) -> np.ndarray:
    n = min(int(FADE * sr), len(a) // 2)
    if n > 1:
        a = a.copy()
        r = np.linspace(0, 1, n, dtype=np.float32)
        a[:n] *= r
        a[-n:] *= r[::-1]
    return a


class Voice:
    """Kokoro (ONNX) with a pronunciation lexicon and an on-disk cache."""

    def __init__(self):
        from kokoro_onnx import Kokoro

        base = Path(os.environ.get("GNCLAB_KOKORO", repo_root() / "lectures/build/kokoro"))
        self.k = Kokoro(str(base / "model.onnx"), str(base / "voices.npz"))
        self.style = self.k.get_voice_style(VOICE)
        self.voices = {v: self.k.get_voice_style(v) for v in self.k.get_voices()}
        self.cache = base / "cache"
        self.cache.mkdir(parents=True, exist_ok=True)
        self._lex = {k.lower(): v for k, v in LEXICON.items()}
        self.last_warnings: list[dict] = []   # sentences of the last wav() without a clean take
        self._rx = re.compile(r"\b(%s)\b" % "|".join(sorted(map(re.escape, self._lex), key=len, reverse=True)), re.I)

    def phonemes(self, text: str) -> str:
        out, pos = [], 0
        for m in self._rx.finditer(text):
            if text[pos:m.start()].strip():
                out.append(self.k.tokenizer.phonemize(text[pos:m.start()]))
            out.append(self._lex[m.group(1).lower()])
            pos = m.end()
        if text[pos:].strip():
            out.append(self.k.tokenizer.phonemize(text[pos:]))
        joined = " ".join(out)
        return re.sub(r"\s+([.,;:!?])", r"\1", joined)

    def style_for(self, tone: str):
        blend = TONES[tone]["blend"]
        if not blend:
            return self.style
        other, w = blend
        return (1 - w) * self.style + w * self.voices[other]

    # -- take selection ------------------------------------------------------
    TAKES = ((1.0, True), (0.97, True), (1.03, True), (1.0, False), (0.94, True), (1.06, True))

    def _whisper(self):
        if not hasattr(self, "_asr"):
            try:
                from gnclab.audio_audit import _model
                d = os.environ.get("GNCLAB_WHISPER", str(repo_root() / "lectures/build/whisper"))
                self._asr = _model(d)
            except ImportError:
                self._asr = None
        return self._asr

    def take_problems(self, sent: str, audio: np.ndarray) -> list[str]:
        """What is wrong with one synthesized sentence: words the recogniser does
        not hear as written, and signal defects (detached sounds, clicks, peaks)."""
        from gnclab.audio_audit import _transcribe, clip_signal_checks, compare
        pad = np.zeros(int(0.3 * SR), np.float32)
        probs = list(clip_signal_checks(np.concatenate([pad, audio, pad]), SR))
        asr = self._whisper()
        if asr is not None:
            ref = take_reference(sent)
            x16 = np.interp(np.arange(0, len(audio), SR / 16000), np.arange(len(audio)), audio).astype(np.float32)
            heard = "".join(w for _, _, w in _transcribe(asr, np.concatenate([np.zeros(4800, np.float32), x16,
                                                                                np.zeros(4800, np.float32)])))
            c = compare(ref, heard)
            if c:
                probs += c["diffs"]
        return probs

    def _best_take(self, sent: str, make, text: str) -> np.ndarray:
        """Try the takes in order; keep the first one without problems, else the
        one with the fewest (and record it, so the render reports it)."""
        best = None
        for factor, tail in self.TAKES:
            a = make(factor, tail)
            probs = self.take_problems(sent, a)
            if not probs:
                return a
            if best is None or len(probs) < len(best[1]):
                best = (a, probs, factor, tail)
        self._clip_warn.append({"sentence": sent, "problems": best[1]})
        return best[0]

    def wav(self, text: str, tone: str = "normal") -> tuple[Path, float]:
        spoken = speakable(text)
        cfg = TONES[tone]
        key = hashlib.sha1(f"{VOICE}|{SPEED}|{SENTENCE_PAUSE}|{QUESTION_PAUSE}|{GAP}|{tone}|{json.dumps(cfg)}|qs2|sym3b|tail7|let1|takes1|fade{FADE}|peak{PEAK}|{spoken}|"
                           f"{json.dumps(LEXICON, sort_keys=True)}".encode()).hexdigest()[:16]
        path = self.cache / f"{key}.wav"
        side = path.with_suffix(".json")
        if not path.exists() or not side.exists():
            self._clip_warn = []
            # One sentence at a time: no automatic mid-sentence chunking, and the
            # pauses between sentences are ours, not the model's.
            parts = [np.zeros(int(cfg["pre"] * SR), np.float32)]
            style = self.style_for(tone)
            speed = SPEED * cfg["speed"]

            def synth(ph, natural_end=True, letter=False):  # noqa: E306
                # Symbol letters always at normal speed and timbre: slowed down, a lone
                # vowel letter gets a soft onset and "A" is heard as "they".
                a, sr = self.k.create(ph, self.style if letter else style, speed=SPEED if letter else speed,
                                      is_phonemes=True)
                assert sr == SR
                if natural_end and not nasal_sibilant_end(ph):
                    a = tighten_tail(a)
                return _fade(a)

            def silence(t):
                return np.zeros(int(t * SR), np.float32)

            def sentence(sent, factor, tail):
                """One sentence at speed factor ``factor`` (symbol letters stay at 1.0)."""
                nonlocal speed
                base, speed = speed, speed * factor
                try:
                    if "⟦" not in sent:
                        a = synth(question_stress(sent, self.phonemes(sent)), tail)
                        return a
                    out = []
                    # Symbol names (learner's choice, "variant 3"): main letter as its own
                    # word with full emphasis, then the subscript letters softer.
                    for k, seg in enumerate(re.split(r"(⟦[A-Z]+⟧)", sent)):
                        if not seg.strip():
                            continue
                        if seg.startswith("⟦"):
                            letters = seg[1:-1]
                            out += [silence(SYMBOL_GAPS[0]), synth(_letter_ipa(letters[0], "ˈ") + ".", False, True),
                                    silence(SYMBOL_GAPS[1])]
                            subs = [_letter_ipa(c, "ˌ") for c in letters[1:-1]] + [_letter_ipa(letters[-1], "ˈ")]
                            out += [synth(" ".join(subs), False, True), silence(SYMBOL_GAPS[2])]
                        else:
                            ph = self.phonemes(seg)
                            out.append(synth(question_stress(sent, ph) if k == 0 else ph, tail))
                    return np.concatenate(out)
                finally:
                    speed = base

            for sent in re.split(r"(?<=[.!?])\s+(?=[A-Za-z0-9\"'(⟦])", spoken.strip()):
                if not sent.strip():
                    continue
                parts.append(self._best_take(sent, lambda f, t: sentence(sent, f, t), text))
                pause = QUESTION_PAUSE if sent.rstrip().endswith("?") else SENTENCE_PAUSE
                parts.append(silence(pause))
            audio = np.concatenate(parts[:-1]) if len(parts) > 1 else np.zeros(1, np.float32)
            peak = float(np.abs(audio).max())
            if peak > PEAK:
                audio = audio * (PEAK / peak)
            pcm = (np.clip(audio, -1, 1) * 32767).astype(np.int16)
            pcm = np.concatenate([pcm, np.zeros(int((GAP + cfg["post"]) * SR), np.int16)])
            with wave.open(str(path), "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
            side.write_text(json.dumps(self._clip_warn))
        self.last_warnings = json.loads(side.read_text())
        with wave.open(str(path), "rb") as r:
            return path, r.getnframes() / r.getframerate()


def qwen_text(spoken: str) -> str:
    """Turn the output of speakable() into plain text for Qwen3-TTS, which
    reads ordinary spelling (no IPA). Letter placeholders become capitals;
    a symbol with subscripts ("A B N") keeps the main letter as its own word,
    the subscripts follow joined ("A, B-N")."""
    t = re.sub(r"ltr([A-Z])", r"\1", spoken)
    t = re.sub(r"⟦([A-Z]+)⟧", lambda m: _qwen_symbol(m.group(1)), t)
    for k, v in QWEN_RESPELL.items():
        t = re.sub(rf"\b{re.escape(k)}\b", v, t)
    t = re.sub(r",\s*([.,;:!?])", r"\1", t)        # a symbol before punctuation
    return " ".join(t.split())


QWEN_SYMBOL = "{main}, {subs},"   # Whisper test: "A B N" fuses to "Abn", "A-B-N" reads as minus
QWEN_RESPELL: dict[str, str] = {}  # written form -> spelling the voice pronounces right


def _qwen_symbol(letters: str) -> str:
    return QWEN_SYMBOL.format(main=letters[0], subs=" ".join(letters[1:]), subs_h="-".join(letters[1:]))


def trim_silence(a: np.ndarray, sr: int = SR, db: float = -50.0, lead: float = 0.03, tail: float = 0.08) -> np.ndarray:
    """Cut the silence the model leaves before and after a sentence (our own
    pauses replace it). Margins keep soft onsets and final consonants."""
    w = int(0.01 * sr)
    if len(a) < 2 * w:
        return a
    loud = np.flatnonzero(_frames_db(a, w) > db)
    if not len(loud):
        return a[:0]
    s = max(0, loud[0] * w - int(lead * sr))
    e = min(len(a), (loud[-1] + 1) * w + int(tail * sr))
    return a[s:e]


class QwenVoice:
    """Qwen3-TTS 1.7B CustomVoice (speaker Ryan) in its own Python environment.

    The model needs torch and the qwen-tts package, which do not fit the
    lecture environment, so it runs as a worker process (gnclab/tts_worker_qwen.py)
    started with GNCLAB_QWEN_PYTHON (default lectures/build/venv-qwen/bin/python).
    Each tone has a delivery instruction (TONES[...]["instruct"]). Generation is
    sampled: a take is a seed. Every sentence is checked like a Kokoro take
    (Whisper + signal checks); the first clean seed wins."""

    def __init__(self):
        import subprocess
        self.python = os.environ.get("GNCLAB_QWEN_PYTHON", str(repo_root() / "lectures/build/venv-qwen/bin/python"))
        self.cache = Path(os.environ.get("GNCLAB_TTS_CACHE", repo_root() / "lectures/build/qwen-cache"))
        self.cache.mkdir(parents=True, exist_ok=True)
        self.last_warnings: list[dict] = []
        self._proc = None
        self._popen = subprocess.Popen

    # Whisper + signal checks are the same as for Kokoro
    _whisper = Voice._whisper
    take_problems = Voice.take_problems

    def _worker(self):
        if self._proc is None or self._proc.poll() is not None:
            import subprocess
            worker = Path(__file__).with_name("tts_worker_qwen.py")
            self._proc = self._popen([self.python, str(worker), QWEN_MODEL, QWEN_SPEAKER],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                                     env={**os.environ, "HF_HUB_DISABLE_XET": "1"})
            if not self._reply().get("ready"):
                raise RuntimeError("Qwen3-TTS worker did not start")
        return self._proc

    def _reply(self) -> dict:
        for line in self._proc.stdout:          # skip library noise on stdout
            line = line.strip()
            if line.startswith("{"):
                return json.loads(line)
        raise RuntimeError(f"Qwen3-TTS worker stopped (exit {self._proc.poll()})")

    BATCH = 3      # sentences per worker call: 6 long ones at once used > 13 GB and the worker was killed

    def synth(self, texts: list[str], instruct: str, seed: int) -> list[np.ndarray]:
        out = []
        for i in range(0, len(texts), self.BATCH):
            chunk = texts[i:i + self.BATCH]
            try:
                out += self._synth(chunk, instruct, seed)
            except RuntimeError as e:
                if "worker stopped" not in str(e):
                    raise
                self._proc = None                     # killed (out of memory): restart, one sentence at a time
                for t in chunk:
                    out += self._synth([t], instruct, seed)
        return out

    def _synth(self, texts: list[str], instruct: str, seed: int) -> list[np.ndarray]:
        import tempfile
        import soundfile as sf
        p = self._worker()
        with tempfile.TemporaryDirectory() as d:
            out = [str(Path(d) / f"{i}.wav") for i in range(len(texts))]
            p.stdin.write(json.dumps({"texts": texts, "seed": seed, "instruct": [instruct] * len(texts),
                                      "out": out}) + "\n")
            p.stdin.flush()
            r = self._reply()
            if not r.get("ok"):
                raise RuntimeError(f"Qwen3-TTS: {r.get('error')}")
            res = []
            for f in out:
                a, sr = sf.read(f, dtype="float32")
                if sr != SR:
                    a = np.interp(np.arange(0, len(a), sr / SR), np.arange(len(a)), a).astype(np.float32)
                res.append(a)
            return res

    def problems(self, text: str, a: np.ndarray) -> list[str]:
        probs = [] if len(a) else ["no audio"]
        words = len(text.split())
        if len(a) / SR > 0.9 * words + 1.5:      # runaway generation (babble or long silences)
            probs.append(f"too long: {len(a) / SR:.1f} s for {words} words")
        return probs + (self.take_problems(text, a) if len(a) else [])

    def wav(self, text: str, tone: str = "normal") -> tuple[Path, float]:
        cfg = TONES[tone]
        sents = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Za-z0-9\"'(⟦])", speakable(text).strip()) if s.strip()]
        sents = [qwen_text(s) for s in sents]
        key = hashlib.sha1(f"qwen1|{QWEN_MODEL}|{QWEN_SPEAKER}|{QWEN_TAKES}|{SENTENCE_PAUSE}|{QUESTION_PAUSE}|{GAP}|"
                           f"{json.dumps(cfg, sort_keys=True)}|fade{FADE}|peak{PEAK}|{json.dumps(sents)}".encode()
                           ).hexdigest()[:16]
        path = self.cache / f"{key}.wav"
        side = path.with_suffix(".json")
        if not path.exists() or not side.exists():
            warn = []
            best: dict[int, tuple[np.ndarray, list[str]]] = {}
            todo = list(range(len(sents)))
            for seed in range(QWEN_TAKES):
                if not todo:
                    break
                for i, a in zip(todo, self.synth([sents[i] for i in todo], cfg["instruct"], seed)):
                    a = _fade(trim_silence(a))
                    probs = self.problems(sents[i], a)
                    if i not in best or len(probs) < len(best[i][1]):
                        best[i] = (a, probs)
                todo = [i for i in todo if best[i][1]]
            for i in todo:
                warn.append({"sentence": sents[i], "problems": best[i][1]})
            parts = [np.zeros(int(cfg["pre"] * SR), np.float32)]
            for i, s in enumerate(sents):
                parts.append(best[i][0])
                if i < len(sents) - 1:
                    parts.append(np.zeros(int((QUESTION_PAUSE if s.rstrip().endswith("?") else SENTENCE_PAUSE) * SR),
                                          np.float32))
            audio = np.concatenate(parts)
            peak = float(np.abs(audio).max()) if len(audio) else 0.0
            if peak > PEAK:
                audio = audio * (PEAK / peak)
            pcm = (np.clip(audio, -1, 1) * 32767).astype(np.int16)
            pcm = np.concatenate([pcm, np.zeros(int((GAP + cfg["post"]) * SR), np.int16)])
            with wave.open(str(path), "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
            side.write_text(json.dumps(warn))
        self.last_warnings = json.loads(side.read_text())
        with wave.open(str(path), "rb") as r:
            return path, r.getnframes() / r.getframerate()


def take_reference(sent: str) -> str:
    """The written form the take check compares a speakable sentence with.
    Spelled acronyms ("T L E", from "TLE") are joined again, so that the audit
    does not read them as matrix symbols; symbols (⟦ABN⟧) become "A B N", which
    the audit expands to the spoken symbol form."""
    ref = re.sub(r"ltr([A-Z])", r"\1", sent)
    ref = re.sub(r"\b[A-Z](?: [A-Z]\b)+", lambda m: m.group(0).replace(" ", ""), ref)
    return re.sub(r"⟦([A-Z]+)⟧", lambda m: " ".join(m.group(1)), ref)


def phonon_text(spoken: str, respell: bool = True) -> str:
    """Plain text for Phonon: letters as capitals, a symbol as spaced letters
    ("A B N"; the blind-test passage was heard correctly this way)."""
    t = re.sub(r"ltr([A-Z])", r"\1", spoken)
    t = re.sub(r"⟦([A-Z]+)⟧", lambda m: _phonon_symbol(m.group(1), m.string[:m.start()]), t)
    for k, v in (PHONON_RESPELL.items() if respell else ()):
        t = re.sub(rf"\b{k}\b", v, t)
    return " ".join(t.split())


# How Phonon speaks a symbol with subscripts. The learner chose this form in a
# listening test of six (2026-12-07): "A B N" alone sounded wrong. All such
# symbols in the course are attitude matrices. "matrix" is left out when the
# narration already says it ("the attitude matrix, A B N") and after "times"
# in a product chain.
PHONON_SYMBOL = "matrix {main}, {subs}"


def _phonon_symbol(letters: str, before: str) -> str:
    t = PHONON_SYMBOL.format(main=letters[0], subs=" ".join(letters[1:]))
    if re.search(r"\b(matri(x|ces)|times)\W*$", before, re.I):   # said already / in a product chain
        t = t.split(" ", 1)[1]
    elif re.search(r"(^|[.!?])\s*$", before):
        t = t[0].upper() + t[1:]
    return t


def phonon_symbols_plain(text: str) -> str:
    """The same expansion on written text ("A B N"), for the audio audit."""
    if re.search(r"\b[A-Z], [A-Z](?: [A-Z])*\b", text):   # already in the spoken form
        return text
    return re.sub(r"\b[A-Z](?:\s+[A-Z]\b)+",
                  lambda m: _phonon_symbol("".join(m.group(0).split()), m.string[:m.start()]), text)


# Fixes found with Whisper on the M01 L1 narration (each clean in every test take):
PHONON_RESPELL = {
    r"([Cc])osine(s?)": r"\1o-sine\2",   # "cosine" was read "kazeen" in every take
    r"r(?= in [A-Z]\b)": "R",             # "r in N" ran together ("rnn"); "R in N" is clear
    r"([Cc])oning": r"\1one-ing",          # M01 L4: "coning" needs the long o
    # M03 L4 (3 of 3 seeds each): "procession", "mutation", "side real" without these
    r"([Pp])recess(\w*)": r"\1re-sess\2",  # precess, precesses, precession, precessing
    r"([Nn])utation(s?)": r"\1oo-tation\2",   # "new-tation" was still "mutation" in 2 M02 L3 clips
    r"([Ss])idereal": r"\1igh-deerial",
    # M03 L1/L4, M04 (3 of 3 seeds each): "apopesis", "ablate", "parafocal" without these
    r"([Aa])poaps(is|es)": r"\1po-aps\2",
    r"([Oo])blate(\w*)": r"\1h-blate\2",   # oblate, oblateness
    r"([Pp])erifocal": r"\1erry-focal",
    r"([Oo])sculat(\w*)": r"\1sk-you-lat\2",   # M04 L2: "oscillating" in 2 of 3 takes without it
    r"([Cc])ostate(s?)": r"\1o state\2",   # M09 L1: "cost state" without it; "co state(s)" 6 of 6 and 6 of 6
    r"Gauss": "Gowss",   # M05 L3: "Goss Markov" in 2 clips; "Gowss" heard as "Gauss" 6 of 6 ("Gaussian" is not touched)
    r"\bAres\b": "Airies",   # M10 L4: "RS-1", "a Res1" without it; "Airies" heard as "Ares I" 6 of 6
    # M08 L1 (3 seeds x 2 sentences): "home in", "holman" and "bioliptic" without these
    r"Hohmann": "Hoe-man",                     # heard "Ho-Man" 6 of 6
    r"([Bb])i-elliptic": r"\1y-ee-liptic",     # heard "bi-eliptic" 6 of 6
    r"chi": "kye", r"Chi": "Kye",            # M08 L2: "qi", "g", "she" without it; "kye" heard "chi"/"Kai" 6 of 6
    r"Phi": "Fee", r"phi": "fee",            # M08 L4: "pi", "by", "fehse" without it; "fee" heard "phi" 6 of 6 (never "fie": heard "five")
    # M07 (2026-12-11): a lone lowercase "s" (the Laplace variable, a sensor position) was dropped or merged
    # ("in s" -> "incest", "the letter s is" -> "the letters is", "sits at s," -> "sits at"). Capital "S" was
    # heard as the letter in 30 of 30 takes over 5 contexts. Possessives ("Ackermann's") are not touched.
    r"(?<!['’])s": "S",
}


class PhononVoice:
    """Phonon 31M (gradium/phonon-31m-en, Apache-2.0), voice Preston.

    The whole say() block is generated in ONE call: no sentence splicing, so
    voice, pace and pauses stay natural inside a block. Runs the ``ptts``
    command (GNCLAB_PTTS, default lectures/build/venv-phonon/bin/ptts) with the
    model files in GNCLAB_PHONON_MODELS (default lectures/build/phonon-models).
    Word rewrites are off: the default rules read "Sun." as "Sunday".
    Generation is sampled: if Whisper or the signal checks find a problem,
    the next seed is tried."""

    def __init__(self):
        self.ptts = os.environ.get("GNCLAB_PTTS", str(repo_root() / "lectures/build/venv-phonon/bin/ptts"))
        self.models = Path(os.environ.get("GNCLAB_PHONON_MODELS", repo_root() / "lectures/build/phonon-models"))
        self.cache = Path(os.environ.get("GNCLAB_TTS_CACHE", repo_root() / "lectures/build/phonon-cache"))
        self.cache.mkdir(parents=True, exist_ok=True)
        self.last_warnings: list[dict] = []

    _whisper = Voice._whisper
    take_problems = Voice.take_problems
    problems = QwenVoice.problems

    def synth(self, text: str, seed: int) -> np.ndarray:
        import subprocess
        import tempfile
        import soundfile as sf
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "a.wav"
            r = subprocess.run([self.ptts, "-m", str(self.models / "phonon"), "--voice-catalog",
                                str(self.models / "phonon-voices"), "--lang", "en", "--quant", "q8_0",
                                "--rewrites", "none", "--seed", str(seed), "--voice", PHONON_VOICE,
                                "-o", str(out), text], capture_output=True, text=True,
                               env={**os.environ, "HF_HUB_OFFLINE": "1"})
            if r.returncode or not out.exists():
                raise RuntimeError(f"ptts failed: {r.stderr[-500:]}")
            a, sr = sf.read(out, dtype="float32")
        if a.ndim > 1:
            a = a.mean(axis=1)
        if sr != SR:
            a = np.interp(np.arange(0, len(a), sr / SR), np.arange(len(a)), a).astype(np.float32)
        return a

    def wav(self, text: str, tone: str = "normal") -> tuple[Path, float]:
        cfg = TONES[tone]
        plain = phonon_text(speakable(text))
        ref = phonon_text(speakable(text), respell=False)     # what a listener should hear
        key = hashlib.sha1(f"phonon1|{PHONON_VOICE}|{PHONON_TAKES}|{GAP}|{cfg['pre']}|{cfg['post']}|"
                           f"fade{FADE}|peak{PEAK}|{plain}".encode()).hexdigest()[:16]
        path = self.cache / f"{key}.wav"
        side = path.with_suffix(".json")
        if not path.exists() or not side.exists():
            best = None
            for seed in range(1, PHONON_TAKES + 1):
                a = _fade(trim_silence(self.synth(plain, seed)))
                probs = self.problems(ref, a)
                if best is None or len(probs) < len(best[1]):
                    best = (a, probs)
                if not probs:
                    break
            warn = [{"sentence": ref, "problems": best[1]}] if best[1] else []
            audio = np.concatenate([np.zeros(int(cfg["pre"] * SR), np.float32), best[0]])
            peak = float(np.abs(audio).max()) if len(audio) else 0.0
            if peak > PEAK:
                audio = audio * (PEAK / peak)
            pcm = (np.clip(audio, -1, 1) * 32767).astype(np.int16)
            pcm = np.concatenate([pcm, np.zeros(int((GAP + cfg["post"]) * SR), np.int16)])
            with wave.open(str(path), "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
            side.write_text(json.dumps(warn))
        self.last_warnings = json.loads(side.read_text())
        with wave.open(str(path), "rb") as r:
            return path, r.getnframes() / r.getframerate()


def make_voice():
    return {"phonon": PhononVoice, "qwen": QwenVoice}.get(BACKEND, Voice)()


@dataclass
class Clip:
    start: float
    duration: float
    scene: "LectureScene"

    @property
    def remaining(self) -> float:
        return max(0.1, self.start + self.duration - self.scene.renderer.time)


class _LectureMixin(VisualAuditMixin):
    lecture_id = "m00.L0"
    title = "Untitled"
    _voice = None
    needs_voice = True               # False: the narration comes from a pack (gnclab/narration.py)

    def setup(self):
        super().setup()
        self.camera.background_color = BG
        if self.needs_voice and _LectureMixin._voice is None:
            _LectureMixin._voice = make_voice()
        self.cues: list[tuple[float, float, str]] = []
        self.take_warnings: list[dict] = []   # narration sentences without a clean take
        self.narration: list[dict] = []   # every say(): times, text, tone, cache file (for the audio audit)
        self.citations: list[dict] = []
        self.chapters: list[dict] = []
        self.style_warnings: list[str] = []
        self._cite_mob = None
        self._visual_setup()

    def play(self, *args, **kwargs):
        super().play(*args, **kwargs)
        self._visual_check()

    def wait(self, *args, **kwargs):
        super().wait(*args, **kwargs)
        self._visual_check()

    # -- narration -------------------------------------------------------
    @contextmanager
    def say(self, text: str, cite: str | None = None, tone: str = "normal"):
        """Narrate ``text``. tone: "normal", "key" (takeaways, inflection
        points), "plain" (restating in plain words), "question" (to the viewer)."""
        text = " ".join(text.split())
        for w in narration_warnings(text):
            self.style_warnings.append(f"{w}: {text[:60]}…")
        path, dur = self._voice.wav(text, tone)
        for w in self._voice.last_warnings:
            self.take_warnings.append({"time": round(self.renderer.time, 1), **w})
        start = self.renderer.time
        self.add_sound(str(path))
        lead = TONES[tone]["pre"]
        self.cues.append((start + lead, start + dur - GAP - TONES[tone]["post"], text))
        self.narration.append({"start": round(start + lead, 3), "end": round(start + dur - GAP - TONES[tone]["post"], 3),
                               "text": text, "tone": tone, "wav": path.name})
        self._narrating_until = start + dur - GAP - TONES[tone]["post"]
        if cite:
            self.citations.append({"time": round(start, 1), "cite": cite, "text": text})
            self._show_cite(cite)
        yield Clip(start, dur, self)
        left = start + dur - self.renderer.time
        if left > 0.02:
            self.wait(left)

    def _show_cite(self, cite: str):
        # Top right, above the heading (top at y = 3.6): video players draw their controls over the bottom
        # of the frame, where the citation used to be (visual audit VIS-14).
        mob = Text(cite, font_size=CITE_FONT, color=GREY_B).to_corner(UR, buff=CITE_BUFF)
        if hasattr(self, "add_fixed_in_frame_mobjects"):
            self.add_fixed_in_frame_mobjects(mob)
        if self._cite_mob is not None:
            self.remove(self._cite_mob)
        self.add(mob)
        self._cite_mob = mob

    def clear_cite(self):
        if self._cite_mob is not None:
            self.remove(self._cite_mob)
            self._cite_mob = None

    # -- structure -------------------------------------------------------
    def chapter(self, name: str):
        """Mark a chapter (shown as a jump point in the app)."""
        self.chapters.append({"title": name, "start": round(self.renderer.time, 1)})

    def title_card(self, subtitle: str = ""):
        mod, les = self.lecture_id.split(".")
        kicker = Text(f"gnclab · Module {int(mod[1:])} · Lesson {les[1:]}", font_size=30, color=ACCENT)
        head = Text(self.title, font_size=54, weight="BOLD", color=WHITE)
        if head.width > 12.5:
            head.scale_to_fit_width(12.5)
        sub = Text(subtitle, font_size=30, color=GREY_B) if subtitle else VGroup()
        grp = VGroup(kicker, head, sub).arrange(DOWN, aligned_edge=LEFT, buff=0.35).to_edge(LEFT, buff=1.0)
        self.chapter(self.title)
        return grp

    def heading(self, text: str):
        """A section heading at the top; also marks a chapter."""
        self.chapter(text)
        return Text(text, font_size=38, weight="BOLD", color=WHITE).to_edge(UP, buff=0.4)


CITE_FONT, CITE_BUFF = 16, 0.08   # citation: top-right corner, between the frame edge and the heading


def _bracketed(rows, decimals: int) -> str:
    """Right-aligned numbers (signs and decimal points line up) inside
    brackets with the same small margin on both sides."""
    ncol = len(rows[0])

    def fmt(v):
        t = f"{float(v):.{decimals}f}"
        return t[1:] if t.startswith("-") and float(t) == 0 else t   # never show "-0"

    body = r" \\ ".join(" & ".join(fmt(v) for v in row) for row in rows)
    return (r"\left[\,\begin{array}{" + "r" * ncol + "}" + body + r"\end{array}\,\right]")


def col_vector(values, decimals: int = 2, **kwargs):
    """A column vector as one LaTeX expression: brackets always fit the content."""
    from manim import MathTex
    return MathTex(_bracketed([[v] for v in values], decimals), **kwargs)


def matrix_tex(rows, decimals: int = 2, **kwargs):
    """A numeric matrix (or row vector) as one LaTeX expression, right-aligned."""
    from manim import MathTex
    return MathTex(_bracketed([list(r) for r in rows], decimals), **kwargs)


def _short(title: str, n: int = 22) -> str:
    t = title.split(":")[0].strip()
    return t if len(t) <= n else t[: n - 1].rstrip() + "…"


MODULE_SHORT = {"m01": "Attitude", "m02": "Dynamics", "m03": "Orbits I", "m04": "Orbits II",
                "m05": "Estim. I", "m06": "Estim. II", "m07": "Control", "m08": "Flight dyn.",
                "m09": "Guidance", "m10": "6-DOF, V&V"}


def course_map(lecture_id: str):
    """A VGroup: the 10 modules as a strip (current one highlighted) and, below
    it, the lessons of the current module (current lesson highlighted).
    Built from the course content, so every lecture shows the same map."""
    from manim import (BLUE_E, GREY_D, RoundedRectangle, Text, VGroup, YELLOW, DOWN, RIGHT)
    from gnclab import content

    mod_id, _ = lecture_id.split(".")
    mods = list(content.MODULES.values())
    # Two rows of five, number and short name inside each box: readable on a phone.
    rects, txts = [], []
    for m in mods:
        cur = m.id == mod_id
        rects.append(RoundedRectangle(width=2.45, height=1.0, corner_radius=0.1,
                                      stroke_color=YELLOW if cur else GREY_D, stroke_width=5 if cur else 3,
                                      fill_color=BLUE_E if cur else "#13253d", fill_opacity=1))
        num = Text(m.id[1:], font_size=30, weight="BOLD", color=WHITE if cur else GREY_B)
        lab = Text(MODULE_SHORT.get(m.id, ""), font_size=30, color=YELLOW if cur else GREY_B)
        txts.append(VGroup(num, lab).arrange(DOWN, buff=0.08))
    k = min(1.0, min(min((2.45 - 0.2) / t.width, (1.0 - 0.14) / t.height) for t in txts))   # one scale for all
    boxes = VGroup(*[VGroup(r, t.scale(k).move_to(r)) for r, t in zip(rects, txts)])
    boxes.arrange_in_grid(rows=2, cols=5, buff=(0.2, 0.2))
    cur_mod = content.module(mod_id)
    title = Text(f"Module {int(mod_id[1:])} · {_short(cur_mod.title, 48)}", font_size=34, color=YELLOW)
    lessons = VGroup()
    for les in cur_mod.lessons:
        cur = les.id == lecture_id
        t = Text(f"L{les.id.split('.L')[1]} · {_short(les.title, 60)}", font_size=30,
                 color=YELLOW if cur else GREY_B, weight="BOLD" if cur else "NORMAL")
        lessons.add(t)
    lessons.arrange(DOWN, aligned_edge=LEFT, buff=0.14)
    grp = VGroup(boxes, title, lessons).arrange(DOWN, buff=0.35)
    if grp.width > 13.0:
        grp.scale_to_fit_width(13.0)
    return grp


def agenda(chapter_titles: list[str]):
    """A VGroup: numbered chapter list for the intro's route overview."""
    from manim import Text, VGroup, DOWN
    rows = VGroup(*[Text(f"{i} · {t}", font_size=30, color=WHITE) for i, t in enumerate(chapter_titles, 1)])
    rows.arrange(DOWN, aligned_edge=LEFT, buff=0.22)
    if rows.height > 5.6:
        rows.scale_to_fit_height(5.6)
    return rows


class LectureScene(_LectureMixin, MovingCameraScene):
    pass


class Lecture3DScene(_LectureMixin, ThreeDScene):
    pass


# ----------------------------------------------------------------------------
# Helpers shared by the lecture scripts (lectures/mXX/LN_*.py)
# ----------------------------------------------------------------------------
# A key sentence starts OVL s into the tail silence of the answer clip.
OVL = 0.3


def _layout_grid(scene) -> tuple:
    """Heading band and content area of the lecture file that defines the
    scene's class (its module constants HEAD_Y0, HEAD_Y1, CX0, CX1, CY0, CY1)."""
    g = next(v for v in (vars(sys.modules[c.__module__]) for c in type(scene).__mro__) if "HEAD_Y0" in v)
    return tuple(g[n] for n in ("HEAD_Y0", "HEAD_Y1", "CX0", "CX1", "CY0", "CY1"))


class LectureTools:
    """Layout check and timing helpers of the lecture scripts.

    Use it before the scene class: ``class Lecture(LectureTools, LectureScene)``.
    A lecture class keeps its own ``_headings: list = []`` and
    ``_small: set = set()``. A lecture that needs a different version of a
    method defines it in its own class. Before this class existed, these
    methods were copied into every lecture script (audit finding AUD-53).
    """

    # -- checks -------------------------------------------------------------
    def play(self, *args, **kwargs):
        super().play(*args, **kwargs)
        self._layout_check()

    def wait(self, *args, **kwargs):
        super().wait(*args, **kwargs)
        self._layout_check()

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
        HEAD_Y0, HEAD_Y1, CX0, CX1, CY0, CY1 = _layout_grid(self)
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
                if not m.submobjects and isinstance(m, VMobject) and len(m.points) and not getattr(m, "audit_ok", False):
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

    # -- timing helpers ------------------------------------------------------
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


# ----------------------------------------------------------------------------
# Render driver
# ----------------------------------------------------------------------------

def _ts(t: float) -> str:
    h, rem = divmod(max(t, 0.0), 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}"


def render(src: Path, out: Path, quality: str = "1080p") -> dict:
    import importlib.util
    import shutil
    import subprocess

    spec = importlib.util.spec_from_file_location(f"lecture_{src.stem}", src)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    cls = mod.Lecture
    lid = cls.lecture_id
    m, les = lid.split(".")
    # One work folder per lecture, so parallel renders of different lectures do not delete each other's files.
    work = repo_root() / "lectures" / "build" / f"media_{m}_{les}"
    # Minimum output resolution is 1080p (learner requirement). "2160p" is allowed for 4K.
    height = {"1080p": 1080, "1440p": 1440, "2160p": 2160}[quality]
    config.pixel_height = height
    config.pixel_width = height * 16 // 9
    config.frame_rate = 30
    config.media_dir = str(work)
    config.output_file = f"{m}_{les}"
    config.disable_caching = True
    config.background_color = BG
    scene = cls()
    scene.render()
    produced = Path(scene.renderer.file_writer.movie_file_path)

    dest = out / m
    dest.mkdir(parents=True, exist_ok=True)
    mp4 = dest / f"{les}.mp4"
    # Re-encode for small size and fast start on phones. The long scripted lectures are speech from a
    # 24 kHz mono pack: 64 kbit/s is enough, and 42 of them must fit into one app package (2 GiB limit).
    rate = "64k" if getattr(cls, "script", None) else "96k"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(produced), "-c:v", "libx264", "-preset", "slow",
                    "-crf", "28", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", rate, "-ac", "1",
                    "-movflags", "+faststart", str(mp4)], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "2", "-i", str(mp4), "-frames:v", "1",
                    "-vf", "scale=640:360", "-q:v", "4", str(dest / f"{les}.jpg")], check=True)
    vtt = ["WEBVTT", ""]
    for a, b, txt in scene.cues:
        vtt += [f"{_ts(a)} --> {_ts(b)}", txt, ""]
    (dest / f"{les}.vtt").write_text("\n".join(vtt))
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(mp4)], capture_output=True, text=True).stdout)
    # QA: silences longer than 1.2 s (dead air while an animation runs without narration).
    det = subprocess.run(["ffmpeg", "-v", "info", "-i", str(mp4), "-af", "silencedetect=noise=-45dB:d=1.2",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    silences = [{"start": round(float(a), 1), "length": round(float(b), 1)} for a, b in
                re.findall(r"silence_start: ([\d.]+)[\s\S]*?silence_duration: ([\d.]+)", det)]
    meta = {"id": lid, "title": cls.title, "duration": round(dur, 1), "chapters": scene.chapters,
            "long_silences": silences, "style_warnings": scene.style_warnings,
            "citations": scene.citations, "narration": scene.narration,
            "late_cues": getattr(scene, "late", []), "long_stills": getattr(scene, "stills", []),
            "visual_findings": scene.visual_findings, "take_warnings": scene.take_warnings, "video": f"{m}/{les}.mp4", "subtitles": f"{m}/{les}.vtt",
            "poster": f"{m}/{les}.jpg", "size_bytes": mp4.stat().st_size}
    (dest / f"{les}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    shutil.rmtree(work, ignore_errors=True)
    return meta


def main(argv=None) -> int:
    import argparse

    p = argparse.ArgumentParser(prog="python -m gnclab.lecture_anim")
    p.add_argument("sources", nargs="+", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--quality", default="1080p", choices=["1080p", "1440p", "2160p"],
                   help="output resolution; 1080p is the minimum")
    a = p.parse_args(argv)
    for src in a.sources:
        meta = render(src, a.out, a.quality)
        print(f"{meta['id']}: {meta['duration'] / 60:.1f} min, {meta['size_bytes'] / 1e6:.1f} MB, "
              f"{len(meta['citations'])} citations, {len(meta['long_silences'])} silences > 1.2 s, "
              f"{len(meta['style_warnings'])} narration style warnings")
        for w in meta["style_warnings"]:
            print(f"   style: {w}")
        for tw in meta["take_warnings"]:
            print(f"   AUDIO {tw['time'] // 60:.0f}:{tw['time'] % 60:04.1f}  no clean take: {tw['sentence'][:60]} {tw['problems']}")
        for vf in meta["visual_findings"]:
            print(f"   VISUAL {vf['time'] // 60:.0f}:{vf['time'] % 60:04.1f}  {vf['problem']}")
        for c in meta["late_cues"]:
            print(f"   LATE {c['passage']} '{c['phrase']}' by {c['late']} s")
        for c in meta["long_stills"]:
            print(f"   STILL {c['seconds']} s from {c['from'] // 60:.0f}:{c['from'] % 60:04.1f}")
        for sil in meta["long_silences"]:
            print(f"   silence {sil['length']} s at {sil['start'] / 60:.2f} min")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
