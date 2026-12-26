"""Make the narration pack of a lecture from its script (see gnclab/narration.py).

    python lectures/pipeline/narrate.py lectures/m01/L1_frames_and_dcms.script.md [--only open.1 build]

A voice model (voice_model.py, Chatterbox Turbo, MIT) reads every passage in one go, so the intonation
runs through the sentences. It follows a sample of the narrator: voice, intonation, pace and pauses.

A language model never reads twice in the same way, and sometimes it reads wrongly. So every sentence is
checked: a recogniser writes down the words, a second one the sounds (phones.py), and both are compared
with the script. LEXICON and MORE_WORDS say how the terms sound. A passage with a problem is read again,
then the sentence alone; the best take of every sentence is kept. What remains is listed in ``report.txt``
next to the pack, for a person to check.

The narrator's voice is a file made by ``--enroll`` from a recording. It is personal data: it stays on
the maintainer's machine or in private storage and never goes into a public repository.

Environment: GNCLAB_TURBO, GNCLAB_WHISPER, GNCLAB_PHONES (model folders), GNCLAB_NARRATOR (voice file),
GNCLAB_VOICE_DIR (packs).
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
SAMPLE = 15.0                                     # s of the recording that the voice model hears
PAUSE = {".": (0.5, 0.9), "?": (0.8, 1.2), "!": (0.5, 0.9)}   # after a sentence: the reader's own pause, within these limits
USUAL = {".": 0.65, "?": 1.0, "!": 0.65}          # between sentences of different takes (measured in the owner's reading)
LONGEST = 0.75                                    # s; longest pause inside a sentence
LEVEL = -21.0                                     # speech level of every sentence, dBFS (RMS)
WHOLE, ALONE, TAKES = 1, 4, 2                     # rounds: whole passages, then sentences with a problem alone, two takes each
SPELL = ("dash", "plain", "dots")                 # ways to write a symbol for the voice, one per round
SOUNDS, SHARE = 1.05, 0.05                        # wrong sounds that lead to another take: this cost and this share of all sounds
# Words where every sound counts: a wrong one turns the meaning around ("can") or gives another word of the course ("arrows").
STRICT = re.compile("(" + "|".join(re.sub("[ˈˌ]", "[ˈˌ]?", w) for w in (
    "nˈɑːt", "kˈænt", "nˈɛvɚ", "ˈæksiːz", "nˈoʊdz?", "ˈɪnklɪnˈeɪʃənz?",              # not, can't, never, axes, node, inclination
    "ˈɛɹɚɹ?z?", "ˈæɹoʊz?", "tˈɜːnz?", "nˈoʊts?", "ɹˈoʊlz?", "pˈʊlz?", "jˈɔː", "kˈɑːlmən",      # error, arrow, turn, note, roll, pull, yaw, Kalman
    "ndθs?", "ɹədθs?", "liənθs?",                                                    # thousandth, hundredth, millionth
)) + r")(?![^\s.,?!])")
READ, VOICE = 40, 48                              # texts read together; takes turned into sound before they are saved
ROOM = 14000                                      # letters of the texts read together, counted with the longest: about 11 GB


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
    text = re.sub(r"(?<![\w'])a(?=[.,;:?]| (?:times|cubed|is|to the power)\b| squared(?:[.,]| (?:times|cancel)))", "ltrA", text)   # the size a, "a times e"
    text = re.sub(r"(?<![\w'])a(?= (?:and|plus) [b-z]\b)", "ltrA", text)
    text = re.sub(r"\b(?!(?:I|A)\b)([A-Z])\b", r"ltr\1", text)       # any other single capital
    text = re.sub(r"(?<=[\w,] )A\b", "ltrA", text)                   # a capital A inside a sentence is a matrix
    text = re.sub(r"(?<![\w'])([b-z])(?![\w'])", r"ltr\1", text)  # vectors and components: r, x, u
    text = re.sub(rf"\bA(?! plus and)(?= ltr|[,.]| (?:{AFTER_A})\b)", "ltrA", text)   # "A B N", "A times x"
    return re.sub(r"\b(ltr[A-Z]) I\b", r"\1 ltrI", text)            # "E C I"


# Words after a matrix A at the start of a sentence. Before other words, "A" is the article.
AFTER_A = "is|times|transpose|inverse|minus|plus|equals|and|hat|dot|delta|has"
FIRST_VOWEL = tuple("ltr" + c for c in "AEFHILMNORSXaefhilmnorsx")
QUIET = {"in", "of", "to", "and", "for", "by", "is", "from", "at", "on", "as", "or", "than", "with"}


SYMBOL = re.compile(r"\bltr[A-Za-z]s?(?: ltr[A-Za-z]s?\b)*")


# Words that the voice says better from another spelling, best one first (tested with phones.py on 4 takes each).
RESPELL = {
    "Molniya": ("Mohl-nee-ya", "Mole-nia", "Molniya"), "apoapsis": ("apo apsis", "appo-apsis", "apoapsis"),
    "Runge Kutta": ("Runga Kutta", "Roonga Koota", "Runge Kutta"), "Fehlberg": ("Failberg", "Fehlberg"),
    "Lyapunov": ("Lyapunov", "Lya-poonoff"), "error": ("errer", "air-er"), "turn": ("tern", "turn"), "Encke": ("Enka", "Enkuh"), "Wahba": ("Wahbah", "Wahba"),
    "Riccati": ("Rick-ahti", "Rickahti"), "Hohmann": ("Hoe-man", "Homan"), "Cholesky": ("Shuh-leskie", "Sholesky"),
    "Legendre": ("Luhzhondruh", "Le-zhondra"), "Dzhanibekov": ("Janibekov",), "Pontryagin": ("Pontriagin", "Pontree-ah-gin"),
    "Crassidis": ("Crasseedis", "Crassidis"), "polhode": ("pole-hoad", "pole-hode"), "separatrices": ("separay-trisees",),
    "axes": ("axeez", "axes"), "quaternion": ("quaternian", "quaternion"), "quaternions": ("quaternians", "quaternions"),
    "W map": ("Double-u map",), "roll": ("rohl", "roll"), "yaw": ("yaw", "yah"), "Ladee": ("Lad-ee", "Laddy"), "Kalman": ("Kahlman", "Kalman"), "unscented": ("un-scented", "unscented"),
    "Nyquist": ("Nigh-quist", "Nykwist"), "vis viva": ("viz veeva", "viss veeva"), "periapsis": ("peri apsis", "perry-apsis"),
    "nutation": ("new-tation", "nutation"), "accelerometer": ("acceler-ometer", "accelerommeter"), "Bode": ("Boady", "Bode"),
    "eccentricity": ("ex-centricity", "eccentricity"), "perigee": ("perry-gee", "perrigee"), "hyperbola": ("hyper-bola", "hyperbola"),
    "Cowell": ("Cowwell", "Cow-ell"), "RADARSAT": ("Radar-sat", "Radar sat"),
}
_RESPELL = re.compile(r"\b(%s)\b" % "|".join(sorted(RESPELL, key=len, reverse=True)), re.I)


def written(text: str, spell: str = SPELL[0]) -> str:
    """The text as the voice model reads it best: symbols as "A-B-N" ("dash"), "A B N" ("plain") or "A.B.N." ("dots")."""
    def word(m):
        ways = next(v for k, v in RESPELL.items() if k.lower() == m[0].lower())
        return ways[SPELL.index(spell) % len(ways)]

    def symbol(m):
        letters = m[0].replace("ltr", "").split()
        if spell == "plain":
            return " ".join(letters)
        letters = [x[0].upper() + x[1:] for x in letters]
        return "-".join(letters) if spell == "dash" else ".".join(letters) + ("." if len(letters) > 1 else "")
    text = SYMBOL.sub(symbol, spoken_text(text)).replace("T-L Es", "TLEs").replace("usage_", "use").replace("nasa", "NASA")
    text = _RESPELL.sub(word, text)
    for a, b in (("\u2026", ","), (":", ","), (";", ","), ("\u2014", ","), ("\u2013", "-"), ("\u201c", '"'), ("\u201d", '"'), ("\u2019", "'")):
        text = text.replace(a, b)
    return text[0].upper() + text[1:]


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

class Lexicon:
    """How every word of the course sounds."""

    def __init__(self):
        from gnclab.lecture_anim import LEXICON
        from kokoro_onnx.tokenizer import Tokenizer
        self.espeak = Tokenizer()
        many = {k + "s": v + ("ɪz" if v[-1] in "sʃ" else "s" if v[-1] == "f" else "z") for k, v in LEXICON.items() if k.startswith("ltr")}
        self.lex = {k.lower(): v for k, v in {**LEXICON, **many, **MORE_WORDS}.items()}     # many: "DCMs"
        self.rx = re.compile(r"\b(%s)('s)?(?!\w)" % "|".join(sorted(map(re.escape, self.lex), key=len, reverse=True)), re.I)

    def _between(self, text: str, before: bool, after: str) -> str:
        """Phonemes of the words between two words of the lexicon."""
        if not text.strip():
            return ""
        ipa, words = self.espeak.phonemize(text).strip().split(" "), text.split()
        if len(ipa) == len(words):                    # at a cut, espeak stresses the small words
            for k in ({0} if before else set()) | ({len(words) - 1} if after else set()):
                if words[k] in QUIET:
                    ipa[k] = ipa[k].replace("ˈ", "").replace("ˌ", "")
            if after.startswith(FIRST_VOWEL) and words[-1].lower() == "the":
                ipa[-1] = "ðɪ"
            if after and words[-1] == "a":            # the article; a symbol is a word of the lexicon
                ipa[-1] = "ɐ"
        return " ".join(ipa)

    def phonemes(self, text: str, mark: bool = False) -> str:
        """espeak phonemes. mark: symbols and the words of STRICT in braces (for phones.py)."""
        out, pos, before = [], 0, False
        for m in self.rx.finditer(text):
            ipa = self.lex[m[1].lower()]
            if m[2]:                                  # "Euler's"
                ipa += "ɪz" if ipa[-1] in "sʃʒz" else "s" if ipa[-1] in "ptkf" else "z"
            out += [self._between(text[pos:m.start()], before, m[1]), f"{{{ipa}}}" if mark and m[1].startswith("ltr") else ipa]
            pos, before = m.end(), True
        out.append(self._between(text[pos:], before, ""))
        ipa = re.sub(r"\s+([.,;:!?])", r"\1", " ".join(x.strip() for x in out if x.strip()))
        return STRICT.sub(r"{\1}", ipa) if mark else ipa


# Words that espeak gets wrong in the scripts (IPA).
MORE_WORDS: dict[str, str] = {
    "Xombie": "zˈɑːmbi", "polhode": "pˈoʊlhoʊd",
    "yaw": "jˈɔː",                                          # the recogniser hears "your" at times: the same sound
    "error quaternion": "ˈɛːɹəɹ kwətˈɜːɹniən", "error quaternions": "ˈɛːɹəɹ kwətˈɜːɹniənz",
    "Kalman": "kˈɑːlmən", "covariances": "koʊvˈɛɹiənsᵻz", "xi": "ksˈaɪ", "mu": "mjˈuː", "Gaussian": "ɡˈaʊsiən", "inclination": "ˌɪnklɪnˈeɪʃən",
    "inclinations": "ˌɪnklɪnˈeɪʃənz", "residual": "ɹᵻzˈɪdʒuːəl", "residuals": "ɹᵻzˈɪdʒuːəlz",
    "Lagrange": "ləɡɹˈɑːnʒ", "Legendre": "ləʒˈɑːndɹə", "Johannes": "joʊhˈɑːnəs", "Leonhard": "lˈeɪənhɑːɹt",
    "Wilhelm": "vˈɪlhɛlm", "Palermo": "pəlˈɛɹmoʊ",
    "use": "jˈuːz", "uses": "jˈuːzᵻz", "usage_": "jˈuːs", "lives": "lˈɪvz",
    "nasa": "nˈæsə", "Es": "ˈiːz",                           # "T L Es"
    "Runge": "ɹˈʊŋɡə", "Runge Kutta": "ɹˈʊŋɡə kˈʊtɑː",      # without the g it was heard as "Ruma"
    "close the loop": "klˈoʊz ðə lˈuːp", "close the outer": "klˈoʊz ðɪ ˈaʊɾɚ", "costates": "kˈoʊstˌeɪts", "costate": "kˈoʊstˌeɪt", "Zurich": "zˈʊɹɪk",
    "Pontryagin": "pˌɑːntɹiˈɑːɡɪn", "tears it": "tˈɛɹz ɪt",
}


# British spellings in the scripts, American ones from the recogniser.
SPELLING = ((r"\b([Cc])olour", r"\1olor"), (r"\b([Nn])eighbour", r"\1eighbor"), (r"\b([Ff])avour", r"\1avor"), (r"\b([Ll])itre", r"\1iter"), (r"\b([Gg])rey", r"\1ray"), (r"\b([Mm])anoeuvr(e|ing)", r"\1aneuver\2"),
            (r"\b([Mm])aneuvere", r"\1aneuver"),
            (r"(?i)\b((?:recogn|memor|organ|minim|maxim|optim|linear|normal|stabil|real|general|summar|factor|initial|synchron)i)s(?=e|ing)", r"\1z"),
            (r"\b([Aa])nalyse", r"\1nalyze"),
            (r"\b(kilo|centi|milli|)metre", r"\1meter"), (r"\b([Cc])entre(?=d)", r"\1entere"), (r"\b([Cc])entre", r"\1enter"))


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


def shorten(a: np.ndarray) -> np.ndarray:
    """No pause inside a sentence longer than LONGEST."""
    for p, q in quiet_runs(a)[::-1]:
        if q - p > LONGEST * SR:
            m = int(LONGEST * SR / 2)
            a = np.concatenate([a[:p + m], a[q - m:]])
    return a


def level(a: np.ndarray) -> np.ndarray:
    a = a * 10 ** ((LEVEL - rms_db(a)) / 20)
    p = np.abs(a).max()
    return a * (0.89 / p) if p > 0.89 else a


def cuts(a: np.ndarray, want: list[list], heard: list[tuple[str, float]]) -> list[int]:
    """Where the sentences of a spoken passage begin: in the pauses next to the times of their sounds.

    want: the sounds that every sentence should have; heard: sounds with their times (both see phones.py)."""
    owner = [k for k, w in enumerate(want) for _ in w]
    first, last = {}, {}
    for i, j, c in phones.align([x for w in want for x in w], [q for q, _ in heard]):
        if i is not None and j is not None and c < 1:
            first.setdefault(owner[i], heard[j][1])
            last[owner[i]] = heard[j][1]
    runs, out = [(p / SR, q / SR) for p, q in quiet_runs(a, least=0.12)], [0]
    for k in range(1, len(want)):
        x, y = last.get(k - 1, out[-1] / SR), first.get(k, len(a) / SR)
        near = [(q - p - 0.6 * max(0.0, p - y, x - q), (p + q) / 2) for p, q in runs if p - 0.4 < y and q + 0.4 > x]
        out.append(int((max(near)[1] if near else (x + y) / 2) * SR))
    return list(np.maximum.accumulate(out)) + [len(a)]


def word_times(lexicon: Lexicon, sentence: str, heard: list[tuple[str, float]], seconds: float) -> list[tuple[float, float]]:
    """Start and end of every word, from the times of its sounds."""
    words = sentence.split()
    want, owner = [], []
    for k, w in enumerate(words):
        ph = phones.wanted(lexicon.phonemes(spoken_text(w)))
        want += ph
        owner += [k] * len(ph)
    times: dict[int, list[float]] = {}
    for i, j, c in phones.align(want, [q for q, _ in heard]):
        if i is not None and j is not None and c < 1:
            times.setdefault(owner[i], []).append(heard[j][1])
    spoken = [(words[k], max(0.0, t[0] - 0.04), t[-1] + 0.08) for k, t in sorted(times.items())]
    return narration.align(words, spoken, seconds)            # fills the gaps


class Take:
    """One spoken sentence."""

    def __init__(self, text, a, words, cost, problems, of, before=0.0, after=0.0):
        self.text, self.a, self.words, self.cost, self.problems = text, a, words, cost, problems
        self.of, self.before, self.after = of, before, after          # its reading; silence at both ends

    def beats(self, other: "Take | None") -> bool:
        return other is None or (bool(self.problems), self.cost) < (bool(other.problems), other.cost)


class Studio:
    def __init__(self, voice_file: Path):
        import voice_model
        d = Path(os.environ.get("GNCLAB_TURBO", BUILD / "turbo"))
        voice = dict(np.load(voice_file))
        self.lexicon = Lexicon()
        self.ear = phones.Ear(os.environ.get("GNCLAB_PHONES", BUILD / "phones"))
        self.reader, self.sound, self.together = voice_model.Reader(d, voice["cond"]), voice_model.Sound(d, voice), voice_model.together
        self.rejected: dict[str, list[int]] = {}             # sentence: takes that a listener did not accept
        self.tag = hashlib.sha1(Path(voice_file).read_bytes()).hexdigest()[:8]
        self.cache = BUILD / "narration-passages"            # may be deleted at any time
        self.cache.mkdir(parents=True, exist_ok=True)

    def read(self, texts: list[tuple[str, int]]) -> list[np.ndarray | None]:
        """The sound of every (text, seed). It is kept on disk: the same seed gives the same reading."""
        spoken = [(written(t, SPELL[k % len(SPELL)]), int(hashlib.sha1(t.encode()).hexdigest()[:6], 16) + k) for t, k in texts]
        files = [self.cache / f"{hashlib.sha1(f'{self.tag}|{k}|{t}'.encode()).hexdigest()[:16]}.npy" for t, k in spoken]
        new = [i for i, f in enumerate(files) if not f.exists()]
        tokens = self.together([spoken[i] for i in new], lambda x: len(x[0]), READ,
                               lambda g: self.reader.read([t for t, _ in g], [k for _, k in g]), ROOM)
        good = [(i, t) for i, t in zip(new, tokens) if t is not None and len(t) > 5]
        for i in set(new) - {i for i, _ in good}:
            np.save(files[i], np.zeros(0, np.int16))         # no end, or no speech

        def sound(group):
            for (i, _), a in zip(group, self.sound.clips([t for _, t in group])):
                np.save(files[i], (32767 * level(a)).astype(np.int16))
            return group
        self.together(good, lambda x: len(x[1]), VOICE, sound)
        clips = [np.load(f).astype(np.float32) / 32767 for f in files]
        return [a if len(a) else None for a in clips]

    def takes(self, sents: list[str], a: np.ndarray, of: int) -> list[Take]:
        """The sentences of a spoken passage, checked."""
        from gnclab.audio_audit import clip_signal_checks
        want = [phones.wanted(self.lexicon.phonemes(spoken_text(s), mark=True)) for s in sents]
        heard = self.ear.listen(to16k(a))
        at, out, pad = cuts(a, want, heard), [], np.zeros(int(0.3 * SR), np.float32)
        for s, w, p, q in zip(sents, want, at, at[1:]):
            whole = a[p:q]
            if q - p < 0.1 * SR:
                out.append(Take(s, whole, [], 99.0, ["not spoken"], of))
                continue
            clip = shorten(trim(whole))
            start = max(0.0, int(np.argmax(np.abs(whole) > 0.012)) / SR - 0.02)
            mine = [(x, t - p / SR - start) for x, t in heard if p <= t * SR < q]
            cost, errors = phones.compare(w, [x for x, _ in mine])
            probs = [x for x in clip_signal_checks(np.concatenate([pad, clip, pad]), SR) if "abrupt" not in x]      # the edges are faded
            if cost > SOUNDS and (cost > SHARE * len(w) or any("*" in e for e in errors)):
                probs.append(f"sounds {cost:.1f}: " + " ".join(errors))
            out.append(Take(s, clip, word_times(self.lexicon, s, mine, len(clip) / SR), cost, probs, of, start, max(0.0, (len(whole) - len(clip)) / SR - start)))
        return out

    def _file(self, text: str) -> Path:
        no = [self.rejected.get(s, []) for s in split_sentences(text)]
        key = f"b4|{no if any(no) else ''}|{self.tag}|{SPELL}|{WHOLE}|{ALONE}|{TAKES}|{SOUNDS}|{SHARE}|{LONGEST}|{LEVEL}|{self.lexicon.phonemes(spoken_text(text))}|{written(text)}"
        return self.cache / f"{hashlib.sha1(key.encode()).hexdigest()[:16]}.npz"

    def speak(self, texts: list[str]) -> None:
        """Read the passages that are not in the cache; keep the best take of every sentence."""
        new = [t for t in dict.fromkeys(texts) if not self._file(t).exists()]
        sents = {t: split_sentences(t) for t in new}
        best: dict[str, list[Take | None]] = {t: [None] * len(sents[t]) for t in new}
        for r in range(WHOLE + ALONE):
            bad = [(t, k) for t in new for k, x in enumerate(best[t]) if x is None or x.problems]
            if not bad:
                break
            if r < WHOLE:
                readings = [(t, list(range(len(sents[t])))) for t in dict.fromkeys(t for t, _ in bad)]
            else:                                            # only the sentence, TAKES times
                readings = [(t, [k]) for t, k in bad for _ in range(TAKES)]
            seeds = [r if r < WHOLE else WHOLE + (r - WHOLE) * TAKES + i % TAKES for i in range(len(readings))]
            clips = self.read([(" ".join(sents[t][k] for k in ks), n) for (t, ks), n in zip(readings, seeds)])
            for (t, ks), n, a in zip(readings, seeds, clips):
                for k, x in zip(ks, self.takes([sents[t][k] for k in ks], a, n) if a is not None else []):
                    if n not in self.rejected.get(x.text, []) and x.beats(best[t][k]):
                        best[t][k] = x
            print(f"  round {r + 1}: {len(readings)} readings, {sum(x is None or bool(x.problems) for t in new for x in best[t])} of "
                  f"{sum(map(len, best.values()))} sentences with a problem", flush=True)
        for t in new:
            self._save(t, best[t])

    def _save(self, text: str, takes: list[Take]) -> None:
        parts, times, probs, t = [], [], [], 0.0
        for k, x in enumerate(takes):
            a, s = level(x.a), x.text
            times += [(round(p + t, 3), round(q + t, 3)) for p, q in x.words]
            probs += [f"{s} :: {p}" for p in x.problems]
            parts.append(a)
            if k < len(takes) - 1:
                end = s.rstrip("'\"")[-1]
                pause = float(np.clip(x.after + takes[k + 1].before, *PAUSE[end])) if x.of == takes[k + 1].of < WHOLE else USUAL[end]
                parts.append(np.zeros(int(pause * SR), np.float32))
            t = sum(map(len, parts)) / SR
        np.savez(self._file(text), a=np.concatenate(parts).astype(np.float32), words=json.dumps(times), problems=json.dumps(probs),
                 takes=[x.of for x in takes])

    def passage(self, text: str):
        """(audio, word times, problems, numbers of the takes) of one passage."""
        self.speak([text])
        d = np.load(self._file(text), allow_pickle=False)
        return d["a"], json.loads(str(d["words"])), json.loads(str(d["problems"])), d["takes"].tolist()


def reject(folder: Path, blocks: dict, listened: Path) -> dict[str, list[int]]:
    """Add the sentences in which listen.py found an error to the rejected takes of a lecture."""
    f = folder / "rejected.json"
    no = json.loads(f.read_text()) if f.exists() else {}
    for line in listened.read_text().splitlines() if listened else []:
        x = json.loads(line)
        b = blocks.get(x["passage"])
        if x["errors"] and b and x["sentence"] in split_sentences(b["said"]):
            no.setdefault(x["sentence"], []).append(b["takes"][split_sentences(b["said"]).index(x["sentence"])])
    f.write_text(json.dumps(no, indent=1, ensure_ascii=False))
    return no


def write_pack(script_path: Path, only: list[str], voice_file: Path, listened: Path | None = None) -> int:
    script = load_script(script_path)
    pack = narration.Narration(script, draft=False)
    pack.folder.mkdir(parents=True, exist_ok=True)
    studio, report, spoken, t0 = Studio(voice_file), [], 0.0, time.time()
    studio.rejected = reject(pack.folder, pack.pack, listened)
    blocks = [b for b in script.blocks if not only or any(b.id == o or b.id.split(".")[0] == o for o in only)]
    studio.speak([b.text for b in blocks])
    for b in blocks:
        a, words, probs, takes = studio.passage(b.text)
        f = pack.folder / f"{b.id}.ogg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-c:a", "libopus", "-b:a", "64k", "-application", "voip", str(f)],
                       input=a.astype(np.float32).tobytes(), check=True)
        pack.pack[b.id] = {"file": f.name, "source": "copy", "sha": narration.text_sha(b.text),
                           "said": b.text, "words": words, "seconds": round(len(a) / SR, 3), "problems": probs, "takes": takes}
        spoken += len(a) / SR
        report += [f"{b.id}: {p}" for p in probs]
    (pack.folder / "narration.json").write_text(json.dumps({"lecture": script.lecture_id, "blocks": pack.pack},
                                                           indent=1, ensure_ascii=False))
    (pack.folder / "report.txt").write_text("\n".join(report) + "\n")
    print("\n".join(report))
    n = sum(len(b.text.split()) for b in blocks)
    print(f"{script.lecture_id}: {len(blocks)} passages, {spoken / 60:.1f} min, {n / spoken * 60:.0f} words per minute, "
          f"{len(report)} to check, made in {(time.time() - t0) / 60:.1f} min", flush=True)
    return 0


def enroll(sources: list[Path], out: Path) -> None:
    """Make the narrator's voice file from a clean recording (its first 15 s)."""
    import onnxruntime as ort
    a = np.concatenate([decode(s) for s in sources])[:int(SAMPLE * SR)]
    encoder = ort.InferenceSession(str(Path(os.environ.get("GNCLAB_TURBO", BUILD / "turbo")) / "speech_encoder.onnx"),
                                   providers=["CPUExecutionProvider"])
    cond, tokens, speaker, features = encoder.run(None, {"audio_values": a[None]})
    np.savez(out, cond=cond, tokens=tokens, speaker=speaker, features=features)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("files", nargs="+", type=Path, help="script file, or recordings with --enroll")
    p.add_argument("--only", nargs="*", default=[], help="passage or chapter ids")
    p.add_argument("--enroll", type=Path, metavar="VOICE.npz", help="make a voice file from recordings")
    p.add_argument("--listened", type=Path, metavar="FILE", help="result of listen.py: speak these sentences again")
    a = p.parse_args(argv)
    if a.enroll:
        enroll(a.files, a.enroll)
        return 0
    if "GNCLAB_NARRATOR" not in os.environ:
        p.error("GNCLAB_NARRATOR must name the voice file (make one with --enroll)")
    for f in a.files:
        write_pack(f, a.only, Path(os.environ["GNCLAB_NARRATOR"]), a.listened)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
