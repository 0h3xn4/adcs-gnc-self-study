"""Make the narration pack of a lecture from its script (see gnclab/narration.py).

    python lectures/pipeline/narrate.py lectures/m01/L1_frames_and_dcms.script.md [--only open.1 build] [--jobs 2]

Two models work one after the other, on the CPU:

1. Kokoro-82M (Apache-2.0) speaks every sentence. It reads phonemes, so the
   pronunciation of every term is fixed in LEXICON and cannot change from
   sentence to sentence. Its delivery is the "professional" part.
2. The speech decoder of Chatterbox Turbo (MIT, ONNX) says the same speech
   again with the sound of the narrator's voice.

The narrator's voice is a file made by ``--enroll`` from a recording. It is
personal data: it stays on the maintainer's machine or in private storage and
never goes into a public repository. Without it, step 2 is left out.

Every sentence is transcribed and compared with the script, and its sounds are
compared with the sounds that it should have (phones.py). A sentence with a
difference is tried again at other speeds; what remains is listed in
``report.txt`` next to the pack, for a person to check.

Environment: GNCLAB_KOKORO, GNCLAB_CHATTERBOX, GNCLAB_WHISPER, GNCLAB_PHONES (model folders),
GNCLAB_NARRATOR (voice file), GNCLAB_VOICE_DIR (packs), GNCLAB_TAKES (sentences spoken before by ``--prepare``,
which does step 1 alone and needs no voice file).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[2]), str(Path(__file__).resolve().parent)]
import phones  # noqa: E402
from gnclab import narration  # noqa: E402
from gnclab.lecture_script import load_script  # noqa: E402
from gnclab.paths import repo_root  # noqa: E402

SR = 24000
BUILD = repo_root() / "lectures" / "build"
TAKES = Path(os.environ.get("GNCLAB_TAKES", BUILD / "takes"))      # sentences spoken by --prepare
BASE_VOICE = "am_michael"
SPEED = {"normal": 0.95, "plain": 0.95, "key": 0.89, "question": 0.91}
PAUSE = {".": 0.65, "?": 1.0, "!": 0.65}          # after a sentence, inside a passage (measured in the owner's reading)
COMMA = 0.27                                      # shortest pause at a comma (same recording)
LEVEL = -21.0                                     # speech level of every sentence, dBFS (RMS)
SYMBOLS = 0.92                                    # pace of a sentence with symbols
BREAK = 0.2                                       # s; longest break inside a symbol
TRIES = ((1.0, 0.0), (1.0, 0.013), (0.93, 0.0), (1.04, 0.013), (0.96, 0.027), (0.9, 0.013))   # (pace, s of silence in front)
PREPARE = (1.0, 0.93, 1.04)                        # paces that --prepare speaks: those of the first tries
SOUNDS, SHARE = 1.05, 0.05                        # wrong sounds that lead to another try: this cost and this share of all sounds
NEGATION = re.compile(r"\bnot\b|n't\b|\bcan\b|\bnever\b|\bno\b")      # "can't" that sounds like "can" is always a problem
CHUNK = 16                                        # passages spoken in one go: fewer runs of the big models
BATCH = 45.0                                      # s of speech in one run of the decoder
SILENCE = 4299                                    # speech token of a silence
TOKENS_MAX = 9.6                                  # s; the speech encoder reads at most 10 s at a time


# -- text to phonemes ---------------------------------------------------------

def spoken_text(text: str) -> str:
    """Script text with the course's symbols marked for the letter pronunciations."""
    from gnclab.lecture_anim import _ACRONYM, _KEEP, SPOKEN
    for k, v in {**SPOKEN, "atan2": "ltrA tan two", "WMAP": "ltrW map", "N A S A": "nasa"}.items():
        text = re.sub(rf"(?<![\w-]){re.escape(k)}(?![\w-])", v, text) if k[0].isalnum() else text.replace(k, v)
    text = _ACRONYM.sub(lambda m: m[0] if m[1] in _KEEP else " ".join("ltr" + c for c in m[1]) + ("s" if m[2] else ""),
                        text)
    text = re.sub(r"\b(in|the|a|no|of|any|its|their) use\b", r"\1 usage_", text)      # the noun, with a sharp s
    text = re.sub(r"\b(angle|cosine|sine|tangent) a\b", r"\1 ltrA", text)
    text = re.sub(r"\bof a(?=[.,?])", "of ltrA", text)               # "R three of a."
    text = re.sub(r"\b(?!(?:I|A)\b)([A-Z])\b", r"ltr\1", text)       # any other single capital
    text = re.sub(r"(?<=[\w,] )A\b", "ltrA", text)                   # a capital A inside a sentence is a matrix
    text = re.sub(r"(?<![\w'])([b-hj-z])(?![\w'])", r"ltr\1", text)  # vectors and components: r, x, u
    text = re.sub(rf"\bA(?= ltr|[,.]| (?:{AFTER_A})\b)", "ltrA", text)   # "A B N", "A times x"
    return re.sub(r"\b(ltr[A-Z]) I\b", r"\1 ltrI", text)            # "E C I"


# Words after a matrix A at the start of a sentence. Before other words, "A" is the article.
AFTER_A = "is|times|transpose|inverse|minus|plus|equals|and|hat|dot|delta|has"
# Letters that belong together as a word. Other capitals in a row are a symbol with its frames ("A B N").
ACRONYMS = set("ECI ECEF TEME SGP TLE UTC UT TAI TT NASA LVLH GPS RSW RAAN PQW GMST WGS RIC ERS JPL APA NEES NIS "
               "TL QR DCM EKF UKF MEKF GNC ADCS IMU GNSS LQR PID".split())
FRAMES = re.compile(r"\bltr[A-Z](?: ltr[A-Za-z]\b)+")
FIRST_VOWEL = tuple("ltr" + c for c in "AEFHILMNORSXaefhilmnorsx")
QUIET = {"in", "of", "to", "and", "for", "by", "is", "from", "at", "on", "as", "or", "than", "with"}


def symbol_breaks(text: str) -> str:
    """"~" between the letters of a matrix with its frames, and after the last one.

    Without it, the voice runs them together: "A B N times r" came out as "A B and times r"."""
    def split(m):
        letters = m[0].replace("ltr", "").split()
        if "".join(letters) in ACRONYMS:
            return m[0]
        if not re.search(r" ltr[A-Z]", m[0]):         # "Q c", "A x": two letters that belong together
            return m[0]
        rest = text[m.end():]
        before = "~ " if re.search(r"\bit $", text[:m.start()]) else ""
        after = "~" if re.match(r" (?!transpose|inverse|hat|dot)\w", rest) else ""
        return before + re.sub(r" (?=ltr[A-Z])", "~ ", m[0]) + after
    return FRAMES.sub(split, text).replace(" ~", "~")


def split_sentences(text: str) -> list[str]:
    return [" ".join(text.split()[i:j]) for i, j in narration.sentences(text)]


# -- signal helpers -------------------------------------------------------------

def rms_db(a: np.ndarray) -> float:
    w = int(0.03 * SR)
    f = a[:len(a) // w * w].reshape(-1, w)
    e = np.sqrt((f ** 2).mean(1)) + 1e-9
    e = e[e > 10 ** (-45 / 20) * e.max() * 10]    # speech frames only
    return float(20 * np.log10(np.sqrt((e ** 2).mean()))) if len(e) else -90.0


def quiet_runs(a: np.ndarray, below: float = -38.0, least: float = 0.06) -> list[tuple[int, int]]:
    """Silences inside a clip, in samples."""
    w = int(0.01 * SR)
    n = len(a) // w
    db = 20 * np.log10(np.sqrt((a[:n * w].reshape(n, w) ** 2).mean(1)) + 1e-9)
    q = db < max(below, db.max() - 42)
    out, i = [], 0
    while i < n:
        if q[i]:
            j = i
            while j < n and q[j]:
                j += 1
            if (j - i) * 0.01 >= least and i > 0 and j < n:
                out.append((i * w, j * w))
            i = j
        else:
            i += 1
    return out


def decode(path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def to16k(a: np.ndarray) -> np.ndarray:
    from scipy.signal import resample_poly
    return resample_poly(a, 2, 3).astype(np.float32)


# -- models ---------------------------------------------------------------------

class Speaker:
    """Step 1: Kokoro with the course lexicon."""

    def __init__(self):
        from gnclab.lecture_anim import LEXICON, tighten_tail, nasal_sibilant_end
        from kokoro_onnx import Kokoro
        d = Path(os.environ.get("GNCLAB_KOKORO", BUILD / "kokoro"))
        self.k = Kokoro(str(d / "model.onnx"), str(d / "voices.npz"))
        self.style = self.k.get_voice_style(BASE_VOICE)
        many = {k + "s": v + ("ɪz" if v[-1] in "sʃ" else "s" if v[-1] == "f" else "z") for k, v in LEXICON.items() if k.startswith("ltr")}
        self.lex = {k.lower(): v for k, v in {**LEXICON, **many, **MORE_WORDS}.items()}     # many: "DCMs"
        self.rx = re.compile(r"\b(%s)('s)?(?!\w)" % "|".join(sorted(map(re.escape, self.lex), key=len, reverse=True)), re.I)
        self._tighten, self._nasal = tighten_tail, nasal_sibilant_end

    def _between(self, text: str, before: bool, after: str) -> str:
        """Phonemes of the words between two words of the lexicon."""
        if not text.strip():
            return ""
        ipa, words = self.k.tokenizer.phonemize(text).strip().split(" "), text.split()
        if len(ipa) == len(words):                    # at a cut, espeak stresses the small words
            for k in ({0} if before else set()) | ({len(words) - 1} if after else set()):
                if words[k] in QUIET:
                    ipa[k] = ipa[k].replace("ˈ", "").replace("ˌ", "")
            if after.startswith(FIRST_VOWEL) and words[-1].lower() == "the":
                ipa[-1] = "ðɪ"
        return " ".join(ipa)

    def phonemes(self, text: str, mark: bool = False) -> str:
        """espeak phonemes. mark: letters of symbols in braces (for the check in phones.py)."""
        out, pos, before = [], 0, False
        for m in self.rx.finditer(text):
            ipa = self.lex[m[1].lower()]
            if m[2]:                                  # "Euler's"
                ipa += "ɪz" if ipa[-1] in "sʃʒz" else "s" if ipa[-1] in "ptkf" else "z"
            out += [self._between(text[pos:m.start()], before, m[1]), f"{{{ipa}}}" if mark and m[1].startswith("ltr") else ipa]
            pos, before = m.end(), True
        out.append(self._between(text[pos:], before, ""))
        return re.sub(r"\s+([.,;:!?~])", r"\1", " ".join(x.strip() for x in out if x.strip()))

    def spoken(self, sentence: str) -> str:
        """What Kokoro reads: its own phone set, and a comma at every break of a symbol."""
        parts = symbol_breaks(spoken_text(sentence)).split("~")
        ipa = ", ".join(self.phonemes(x) for x in parts)
        for a, b in KOKORO:
            ipa = ipa.replace(a, b)
        return ipa

    def speech(self, ph: str, speed: float, keep: bool = False) -> np.ndarray:
        """Kokoro's speech, from a prepared file if there is one (--prepare)."""
        import soundfile
        f = TAKES / f"{hashlib.sha1(f'{BASE_VOICE}|{speed:.4f}|{ph}'.encode()).hexdigest()[:16]}.flac"
        if f.exists():
            return 2.0 * soundfile.read(f, dtype="float32")[0]
        a, sr = self.k.create(ph, self.style, speed=speed, is_phonemes=True)
        assert sr == SR
        if keep:
            f.parent.mkdir(parents=True, exist_ok=True)
            soundfile.write(f, a / 2.0, SR)
        return a

    def say(self, sentence: str, tone: str, factor: float) -> np.ndarray:
        ph, text = self.spoken(sentence), spoken_text(sentence)
        slow = SYMBOLS if re.search(r"\bltr", text) else 1.0
        a = self.speech(ph, SPEED[tone] * factor * slow)
        a = a if self._nasal(ph) else self._tighten(a)
        if "~" in symbol_breaks(text) and "," not in sentence:
            for p, q in quiet_runs(a)[::-1]:          # a break inside a symbol is short
                if q - p > BREAK * SR:
                    a = np.concatenate([a[:p + int(BREAK * SR / 2)], a[q - int(BREAK * SR / 2):]])
        return a


# espeak phones -> the phone set that Kokoro was trained with (hexgrad/misaki, espeak.py)
KOKORO = (("aɪ", "I"), ("aʊ", "W"), ("dʒ", "ʤ"), ("eɪ", "A"), ("tʃ", "ʧ"), ("ɔɪ", "Y"), ("oʊ", "O"), ("ɜːɹ", "ɜɹ"),
          ("ɜː", "ɜɹ"), ("ɪə", "iə"), ("əl", "ᵊl"), ("ɚ", "əɹ"), ("ɐ", "ə"), ("ɾ", "T"), ("ʔn", "tᵊn"), ("ʔ", "t"), ("ː", ""))


# Words that Kokoro's phonemizer gets wrong in the new scripts (IPA).
MORE_WORDS: dict[str, str] = {
    "Xombie": "zˈɑːmbi",
    "yaw": "jˈɔː",                                          # the recogniser hears "your" at times: the same sound
    "error quaternion": "ˈɛːɹəɹ kwətˈɜːɹniən", "error quaternions": "ˈɛːɹəɹ kwətˈɜːɹniənz",
    "xi": "ksˈaɪ", "mu": "mjˈuː", "Gaussian": "ɡˈaʊsiən", "inclination": "ˌɪnklɪnˈeɪʃən",
    "inclinations": "ˌɪnklɪnˈeɪʃənz", "residual": "ɹᵻzˈɪdʒuːəl", "residuals": "ɹᵻzˈɪdʒuːəlz",
    "Lagrange": "ləɡɹˈɑːnʒ", "Legendre": "ləʒˈɑːndɹə", "Johannes": "joʊhˈɑːnəs", "Leonhard": "lˈeɪənhɑːɹt",
    "Wilhelm": "vˈɪlhɛlm", "Palermo": "pəlˈɛɹmoʊ",
    "use": "jˈuːz", "uses": "jˈuːzᵻz", "usage_": "jˈuːs", "lives": "lˈɪvz",
    "nasa": "nˈæsə", "Es": "ˈiːz",                           # "T L Es"
    "Runge": "ɹˈʊŋɡə", "Runge Kutta": "ɹˈʊŋɡə kˈʊtɑː",      # without the g it was heard as "Ruma"
    "close the loop": "klˈoʊz ðə lˈuːp", "close the outer": "klˈoʊz ðɪ ˈaʊɾɚ", "costates": "kˈoʊstˌeɪts", "costate": "kˈoʊstˌeɪt", "Zurich": "zˈʊɹɪk",
    "Pontryagin": "pˌɑːntɹiˈɑːɡɪn", "tears it": "tˈɛɹz ɪt",
}


class Narrator:
    """Step 2: the narrator's voice (Chatterbox Turbo speech encoder and decoder)."""

    def __init__(self, voice_file: Path | None):
        import onnxruntime as ort
        d = Path(os.environ.get("GNCLAB_CHATTERBOX", BUILD / "chatterbox")) / "onnx"
        so = ort.SessionOptions()
        so.intra_op_num_threads = int(os.environ.get("GNCLAB_THREADS", "4"))
        load = lambda n: ort.InferenceSession(str(d / f"{n}.onnx"), so, providers=["CPUExecutionProvider"])  # noqa: E731
        self.enc, self.dec = load("speech_encoder"), load("conditional_decoder")
        self.voice = dict(np.load(voice_file)) if voice_file else None

    def encode(self, a: np.ndarray):
        _, tokens, spk, feat = self.enc.run(None, {"audio_values": a[None].astype(np.float32)})
        return tokens, spk, feat

    def tokens(self, a: np.ndarray) -> np.ndarray:
        cuts = [0]
        while len(a) - cuts[-1] > TOKENS_MAX * SR:          # long sentence: cut in its longest pause
            lo, hi = cuts[-1] + 2 * SR, cuts[-1] + int(TOKENS_MAX * SR)
            runs = [(q - p, (p + q) // 2) for p, q in quiet_runs(a) if lo < (p + q) // 2 < hi]
            cuts.append(max(runs)[1] if runs else hi)
        cuts.append(len(a))
        return np.concatenate([self.encode(a[x:y])[0] for x, y in zip(cuts, cuts[1:])] + [np.full((1, 3), SILENCE)], 1)

    def convert(self, clips: list[np.ndarray]) -> list[np.ndarray]:
        """The clips in the narrator's voice. One run of the decoder for all of them: every run
        costs as much as ten more seconds of speech, because the voice sample goes in first."""
        tok, v = [self.tokens(a) for a in clips], self.voice
        st = np.concatenate([v["tokens"], *tok], 1).astype(np.int64)
        out = self.dec.run(None, {"speech_tokens": st, "speaker_embeddings": v["speaker"],
                                  "speaker_features": v["features"]})[0].squeeze()
        n = np.cumsum([0] + [x.shape[1] for x in tok])
        k = len(out) / n[-1]                                 # samples per token
        return [out[int(p * k):int(q * k)] for p, q in zip(n, n[1:])]

    def likeness(self, a: np.ndarray) -> float:
        s, r = self.encode(a[:10 * SR])[1].ravel(), self.voice["speaker"].ravel()
        return float(s @ r / np.linalg.norm(s) / np.linalg.norm(r))


class Listener:
    """Checks every sentence with a speech recogniser and gives the word times."""

    def __init__(self):
        from gnclab.audio_audit import _model
        self.m = _model(os.environ.get("GNCLAB_WHISPER", str(BUILD / "whisper")))

    def hear(self, a: np.ndarray):
        from gnclab.audio_audit import _transcribe
        pad = np.zeros(4800, np.float32)
        return [(w.strip(), max(0.0, s - 0.3), max(0.0, e - 0.3))
                for s, e, w in _transcribe(self.m, np.concatenate([pad, to16k(a), pad]))]

    def problems(self, sentence: str, a: np.ndarray, heard) -> list[str]:
        from gnclab.audio_audit import clip_signal_checks, compare
        pad = np.zeros(int(0.3 * SR), np.float32)
        out = list(clip_signal_checks(np.concatenate([pad, a, pad]), SR))
        said = re.sub(r"(?<=\d) -(?=\d)", " ", " ".join(w for w, _, _ in heard))      # "3 -2 -1" is "three two one"
        c = compare(reference(sentence), said)
        return out + (c["diffs"] if c else [])


# British spellings in the scripts, American ones from the recogniser.
SPELLING = ((r"\b([Cc])olour", r"\1olor"), (r"\b([Gg])rey", r"\1ray"), (r"\b([Mm])anoeuvr(e|ing)", r"\1aneuver\2"),
            (r"\b([Mm])aneuvere", r"\1aneuver"),
            (r"(?i)\b((?:recogn|memor|organ|minim|maxim|optim|linear|normal|stabil|real|general|summar|factor|initial|synchron)i)s(?=e|ing)", r"\1z"),
            (r"\b([Aa])nalyse", r"\1nalyze"),
            (r"\b(kilo|centi|milli|)metre", r"\1meter"), (r"\b([Cc])entre", r"\1enter"))


def reference(sentence: str) -> str:
    """What the recogniser should write for a sentence (symbols as joined letters)."""
    s = re.sub(r"\batan2\b", "A tan two", sentence)
    for uk, us in SPELLING:
        s = re.sub(uk, us, s)
    return re.sub(r"\b[A-Z](?: [A-Z]\b)+", lambda m: m[0].replace(" ", ""), s)


# -- one passage ----------------------------------------------------------------

def trim(a: np.ndarray, keep=(0.02, 0.06)) -> np.ndarray:
    from gnclab.lecture_anim import _fade, trim_silence
    return _fade(trim_silence(a, SR, -46.0, *keep))


def widen_commas(a: np.ndarray, sentence: str, least: float = COMMA) -> np.ndarray:
    """Give every pause that belongs to a comma at least ``least`` seconds."""
    n = len(re.findall(r",", sentence))
    runs = sorted(sorted(quiet_runs(a), key=lambda r: r[0] - r[1])[:n], reverse=True)
    for p, q in runs:
        need = int(least * SR) - (q - p)
        if need > 0:
            m = (p + q) // 2
            a = np.concatenate([a[:m], np.zeros(need, a.dtype), a[m:]])
    return a


def level(a: np.ndarray) -> np.ndarray:
    a = a * 10 ** ((LEVEL - rms_db(a)) / 20)
    p = np.abs(a).max()
    return a * (0.89 / p) if p > 0.89 else a


class Studio:
    def __init__(self, voice_file: Path | None):
        self.speaker, self.listener = Speaker(), Listener()
        self.ear = phones.Ear(os.environ.get("GNCLAB_PHONES", BUILD / "phones"))
        self.narrator = Narrator(voice_file) if voice_file else None
        self.tag = hashlib.sha1(Path(voice_file).read_bytes()).hexdigest()[:8] if voice_file else BASE_VOICE
        self.cache = BUILD / "narration-sentences"
        self.cache.mkdir(parents=True, exist_ok=True)

    def _file(self, s: str, tone: str) -> Path:
        key = hashlib.sha1(f"n3|{self.tag}|{BASE_VOICE}|{SPEED[tone]}|{COMMA}|{LEVEL}|{SYMBOLS}|{BREAK}|{TRIES}|{SOUNDS}|"
                           f"{self.speaker.spoken(s)}".encode()).hexdigest()[:16]
        return self.cache / f"{key}.npz"

    def clips(self, sents: list[tuple[str, str]], how=TRIES[0]) -> list[np.ndarray]:
        """The spoken sentences. ``sents``: (sentence, tone)."""
        first = np.zeros(int(how[1] * SR), np.float32)       # moves the grid of the speech encoder a little
        out = [np.concatenate([first, widen_commas(trim(self.speaker.say(s, tone, how[0])), s)]) for s, tone in sents]
        if self.narrator:
            groups, left = [[]], BATCH
            for a in out:
                if len(a) / SR > left and groups[-1]:
                    groups.append([])
                    left = BATCH
                groups[-1].append(a)
                left -= len(a) / SR
            out = [trim(b) for g in groups for b in self.narrator.convert(g)]
        return [level(a) for a in out]

    def hear(self, clips: list[np.ndarray]) -> list[list]:
        """The words in every clip with their times. One run for all clips: the recogniser takes as
        long for one second as for thirty, and the context prevents false alarms."""
        gap, at, parts, t = np.zeros(int(0.7 * SR), np.float32), [], [], 0.0
        for a in clips:
            at.append(t)
            parts += [a, gap]
            t += (len(a) + len(gap)) / SR
        words = self.listener.hear(np.concatenate(parts)) if parts else []
        return [[(w, max(0.0, p - x), max(0.0, q - x)) for w, p, q in words
                 if x - 0.3 < (p + q) / 2 < x + len(a) / SR + 0.3] for a, x in zip(clips, at)]

    def sounds(self, s: str, a: np.ndarray) -> tuple[float, list[str]]:
        """(cost, problems) of the sounds of a spoken sentence."""
        want = phones.wanted(self.speaker.phonemes(spoken_text(s), mark=True))
        cost, errors = phones.compare(want, self.ear.hear(to16k(a)))
        wrong = cost > SOUNDS and (cost > SHARE * len(want) or any("*" in e for e in errors))
        return cost, [f"sounds {cost:.1f}: " + " ".join(errors)] if wrong else []

    def speak(self, sents: list[tuple[str, str]]) -> None:
        """Speak the sentences that are not in the cache, check them, and speak those with a
        problem again. The best take of each goes to the cache."""
        new = {self._file(*x): x for x in sents}
        new = {f: x for f, x in new.items() if not f.exists()}
        best = {}                                            # file: (cost, audio, words, problems)
        for how in TRIES:
            todo = [f for f in new if f not in best or best[f][3]]
            if not todo:
                break
            takes = []
            for f, a in zip(todo, self.clips([new[f] for f in todo], how)):
                cost, probs = self.sounds(new[f][0], a)
                if f not in best or cost < best[f][0]:       # else the words can not make it the best take
                    takes.append((f, a, cost, probs))
            for (f, a, cost, probs), heard in zip(takes, self.hear([t[1] for t in takes])):
                words = self.listener.problems(new[f][0], a, heard)
                if cost <= SOUNDS and not probs:             # every sound is right: the recogniser guessed another word
                    words = [w for w in words if not re.match(r"(replace|insert|delete)\b", w) or NEGATION.search(w)]
                if f not in best or cost + len(words) < best[f][0]:
                    best[f] = (cost + len(words), a, heard, words + probs)
        for f, (_, a, heard, probs) in best.items():
            np.savez(f, a=a.astype(np.float32), heard=json.dumps(heard), problems=json.dumps(probs))

    def passage(self, text: str, tone: str):
        """(audio, word times, problems) of one passage. Sentences are cached."""
        sents = split_sentences(text)
        self.speak([(s, tone) for s in sents])
        got = [np.load(self._file(s, tone), allow_pickle=False) for s in sents]
        parts, at, t = [], [], 0.0
        for k, (s, d) in enumerate(zip(sents, got)):
            at.append(t)
            parts.append(d["a"])
            if k < len(sents) - 1:
                parts.append(np.zeros(int(PAUSE[s.rstrip("'\"")[-1]] * SR), np.float32))
            t = sum(map(len, parts)) / SR
        times, probs = [], []
        for s, d, x in zip(sents, got, at):
            probs += [f"{s} :: {p}" for p in json.loads(str(d["problems"]))]
            times += [(round(p + x, 3), round(q + x, 3))
                      for p, q in narration.align(s.split(), [tuple(h) for h in json.loads(str(d["heard"]))], len(d["a"]) / SR)]
        return np.concatenate(parts), times, probs


def write_pack(script_path: Path, only: list[str], voice_file: Path | None) -> int:
    script = load_script(script_path)
    pack = narration.Narration(script, draft=False)
    pack.folder.mkdir(parents=True, exist_ok=True)
    studio, report, spoken, t0 = Studio(voice_file), [], 0.0, time.time()
    blocks = [b for b in script.blocks if not only or any(b.id == o or b.id.split(".")[0] == o for o in only)]
    for k, b in enumerate(blocks):
        if k % CHUNK == 0:
            studio.speak([(s, c.tone) for c in blocks[k:k + CHUNK] for s in split_sentences(c.text)])
        a, words, probs = studio.passage(b.text, b.tone)
        f = pack.folder / f"{b.id}.ogg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-c:a", "libopus", "-b:a", "48k", "-application", "voip", str(f)],
                       input=a.astype(np.float32).tobytes(), check=True)
        pack.pack[b.id] = {"file": f.name, "source": "copy" if voice_file else "model", "sha": narration.text_sha(b.text),
                           "said": b.text, "words": words, "seconds": round(len(a) / SR, 3), "problems": probs}
        spoken += len(a) / SR
        for p in probs:
            report.append(f"{b.id}: {p}")
        print(f"{b.id}: {len(a) / SR:.1f} s, {len(probs)} to check, {time.time() - t0:.0f} s for {spoken:.0f} s",
              flush=True)
        (pack.folder / "narration.json").write_text(json.dumps({"lecture": script.lecture_id, "blocks": pack.pack},
                                                               indent=1, ensure_ascii=False))
    (pack.folder / "report.txt").write_text("\n".join(report) + "\n")
    print("\n".join(report))
    return 0


def prepare(script_path: Path) -> None:
    """Step 1 for every sentence of a lecture. It needs no voice file, so it can run on a public computer."""
    speaker, start = Speaker(), time.time()
    sents = [(s, b.tone) for b in load_script(script_path).blocks for s in split_sentences(b.text)]
    speech = speaker.speech
    speaker.speech = lambda ph, speed: speech(ph, speed, keep=True)
    for k, pace in enumerate(PREPARE):
        for s, tone in sents:
            speaker.say(s, tone, pace)
        print(f"{script_path.name}: pace {k + 1} of {len(PREPARE)}, {len(sents)} sentences, {time.time() - start:.0f} s", flush=True)


def enroll(sources: list[Path], out: Path) -> None:
    """Make the narrator's voice file from a clean recording (the first 10 s of it are the model)."""
    a = np.concatenate([decode(s) for s in sources])
    n = Narrator(None)
    tokens, spk, feat = n.encode(level(a))
    np.savez(out, tokens=tokens, speaker=spk, features=feat)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("files", nargs="+", type=Path, help="script file, or recordings with --enroll")
    p.add_argument("--only", nargs="*", default=[], help="passage or chapter ids")
    p.add_argument("--enroll", type=Path, metavar="VOICE.npz", help="make a voice file from recordings")
    p.add_argument("--prepare", action="store_true", help="only step 1: the sentences in the stock voice (GNCLAB_TAKES)")
    a = p.parse_args(argv)
    if a.enroll:
        enroll(a.files, a.enroll)
        return 0
    if a.prepare:
        for f in a.files:
            prepare(f)
        return 0
    v = os.environ.get("GNCLAB_NARRATOR")
    for f in a.files:
        write_pack(f, a.only, Path(v) if v else None)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
