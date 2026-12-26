"""Audio audit for rendered lectures (maintainers).

Checks the finished MP4, not the script:

1. clipping   - samples at (or near) full scale
2. clicks     - sudden jumps in the waveform that are much larger than the
                local signal (audible as ticks or "hiccups")
3. overlaps   - narration cues that start before the previous one ended
4. speech     - Whisper transcribes the audio; every subtitle cue is
                compared word by word with what was actually heard.
                Missing words at the start or end of a cue are reported as
                cut-offs; low similarity as garbled speech.

Usage:
    HF_HUB_DISABLE_XET=1 python -m gnclab.audio_audit path/to/L1.mp4 [--model-dir DIR]

Exit code 1 if any problem is found. Needs ffmpeg and faster-whisper.
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ONES = "zero one two three four five six seven eight nine".split()
TEENS = "ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def _int_words(n: int) -> str:
    """Cardinal number words ("6378" -> "six thousand three hundred seventy eight")."""
    if n < 10:
        return ONES[n]
    if n < 20:
        return TEENS[n - 10]
    if n < 100:
        return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    if n < 1000:
        rest = n % 100
        return ONES[n // 100] + " hundred" + ("" if rest == 0 else " " + _int_words(rest))
    for scale, name in ((10 ** 6, "million"), (1000, "thousand")):
        if scale <= n < 1000 * scale:
            hi, rest = divmod(n, scale)
            return _int_words(hi) + " " + name + ("" if rest == 0 else " " + _int_words(rest))
    return " ".join(ONES[int(d)] for d in str(n))


def _num_words(tok: str) -> str:
    tok = tok.replace(",", "")
    neg = tok.startswith("-")
    tok = tok.lstrip("-")
    if "." in tok:
        a, b = tok.split(".", 1)
        out = (_int_words(int(a)) if a else "zero") + " point " + " ".join(ONES[int(d)] for d in b if d.isdigit())
    else:
        out = _int_words(int(tok))
    return ("minus " + out) if neg else out


_IRREGULAR_ORDINALS = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth",
                       "nine": "ninth", "twelve": "twelfth"}


def _ordinal_words(n: int) -> str:
    """"21" -> "twenty first" (the recogniser writes "21st" for "twenty first")."""
    *head, last = _int_words(n).split()
    last = _IRREGULAR_ORDINALS.get(last) or (last[:-1] + "ieth" if last.endswith("y") else last + "th")
    return " ".join(head + [last])


_UNITS = {w: i for i, w in enumerate(ONES)}
_TEEN = {w: 10 + i for i, w in enumerate(TEENS)}
_TEN = {w: 10 * i for i, w in enumerate(TENS) if w != "_"}
_SCALE = {"thousand": 1000, "million": 10 ** 6}
_NUMBER_WORDS = set(_UNITS) | set(_TEEN) | set(_TEN) | {"hundred"} | set(_SCALE)


def _two_digit(w: list[str], i: int) -> tuple[int, int] | None:
    """10..99 written as a teen or a tens word with an optional unit: (value, end)."""
    if i < len(w) and w[i] in _TEEN:
        return _TEEN[w[i]], i + 1
    if i < len(w) and w[i] in _TEN:
        if i + 1 < len(w) and w[i + 1] in _UNITS and w[i + 1] != "zero":
            return _TEN[w[i]] + _UNITS[w[i + 1]], i + 2
        return _TEN[w[i]], i + 1
    return None


def _cardinal(w: list[str], i: int) -> tuple[int, int] | None:
    """The longest cardinal number in words from w[i]: (value, end). Standard
    grammar ("fourteen thousand four hundred and one", "a hundred"), plus years
    and clock times said in pairs ("nineteen sixty two", "twenty twenty six",
    "eighteen oh one", "forty seven thirteen")."""
    n = len(w)
    total, cur, last, scale_max, j = 0, 0, None, 10 ** 12, i
    if j + 1 < n and w[j] == "a" and w[j + 1] in ("hundred", *_SCALE):
        cur, last, j = 1, "unit", j + 1
    while j < n:
        x = w[j]
        if x == "zero":
            if last is None:
                cur, last, j = 0, "zero", j + 1
            break                                  # "zero" stands alone
        if x in _UNITS and last in (None, "tens", "hundred", "scale"):
            cur, last = cur + _UNITS[x], "unit"
        elif x in _TEEN and last in (None, "hundred", "scale"):
            cur, last = cur + _TEEN[x], "teen"
        elif x in _TEN and last in (None, "hundred", "scale"):
            cur, last = cur + _TEN[x], "tens"
        elif x == "hundred" and last in ("unit", "teen", "tens") and 0 < cur < 100:
            cur, last = cur * 100, "hundred"
        elif x in _SCALE and last in ("unit", "teen", "tens", "hundred") and 0 < cur and _SCALE[x] < scale_max:
            total, cur, last, scale_max = total + cur * _SCALE[x], 0, "scale", _SCALE[x]
        elif x == "and" and last in ("hundred", "scale"):
            # "four hundred and one", but not "nineteen hundred and twenty one hundred"
            k = j + 1
            tail = _two_digit(w, k) or ((_UNITS[w[k]], k + 1) if k < n and w[k] in _UNITS else None)
            follows = w[tail[1]] if tail and tail[1] < n else ""
            if last == "hundred" and cur < 1000 and _SCALE.get(follows, scale_max) < scale_max:
                last, j = "hundred", k             # "eight hundred and seventy six thousand"
                continue
            if tail is None or follows in ("hundred", *_SCALE):
                break
            last = "scale"
        else:
            break
        j += 1
    if last is None:
        return None
    value = total + cur
    # Pairs: "nineteen sixty two" = 1962, "eighteen oh one" = 1801.
    first = _two_digit(w, i)
    if first and first[1] == j and j < n:
        second = _two_digit(w, j)
        if second is None and w[j] == "oh" and j + 1 < n and w[j + 1] in _UNITS:
            second = (_UNITS[w[j + 1]], j + 2)
        if second:
            return first[0] * 100 + second[0], second[1]
    return value, j


def _numbers(words: list[str]) -> list[str]:
    """Each number becomes one token "#<digits>", so that "seven thousand",
    "7,000" and "7000" compare equal. Decimals join their number ("#0.6")."""
    out, i, n = [], 0, len(words)
    while i < n:
        r = _cardinal(words, i)
        tok, j = (f"#{r[0]}", r[1]) if r else ("", i)
        if j < n - 1 and words[j] == "point" and words[j + 1] in _UNITS:
            tok, j = (tok or "#") + ".", j + 1
            while j < n and words[j] in _UNITS:
                # "zero point six zero point eight": the zero before "point" starts the next number
                if words[j] == "zero" and j + 1 < n and words[j + 1] == "point" and not tok.endswith("."):
                    break
                tok, j = tok + str(_UNITS[words[j]]), j + 1
        if tok:
            out.append(tok)
            i = j
        else:
            out.append(words[i])
            i += 1
    return out


# One spelling for words that sound the same or that the recogniser abbreviates.
# Verified on the 2026-12-11 re-render (render-audio-flags.txt): each pair was
# reported in a take that a listener hears as written.
_CANON = {
    "km": "kilometers", "kilometres": "kilometers", "kilometer": "kilometers", "kilometre": "kilometers",
    "kg": "kilograms", "kilogram": "kilograms", "ms": "milliseconds", "millisecond": "milliseconds",
    "kn": "kilonewtons", "kilonewton": "kilonewtons", "ghz": "gigahertz", "vs": "versus",
    # Greek letters and Q heard as the word with the same sound
    "new": "nu", "cue": "q", "queue": "q", "fee": "phi", "buy": "bi", "bye": "bi",
    "root": "route", "breaks": "brakes", "plane": "plain", "polls": "poles", "ark": "arc", "it's": "its",
    "role": "roll", "yah": "yaw",
    # proper names, spelled as they sound
    "allen": "allan", "waba": "wahba", "schuster": "shuster", "ackerman": "ackermann", "homan": "hohmann",
    "hoeman": "hohmann", "mastin": "masten", "ladie": "ladee", "ladi": "ladee", "klopper": "clopper",
    "biermann": "bierman", "valado": "vallado", "julien": "julian",
}


def _canon(w: str) -> str:
    if w in _CANON:
        return _CANON[w]
    stem, poss = (w[:-2], "'s") if w.endswith("'s") else (w, "")
    return _CANON.get(stem, stem) + poss


def normalize(text: str) -> list[str]:
    t = text.lower().replace("°", " degrees").replace("%", " percent").replace("&", " and ")
    t = re.sub(r"(?<=\d) \.(?=\d)", ".", t)
    t = re.sub(r"(?<=\d)-(?=\d)", " ", t)          # "1-2" is "one two", not "one minus two"
    t = re.sub(r"(?<=\d)-(?=[a-z]\b)", " minus ", t)   # "1-p" is "one minus p"
    t = re.sub(r"\b(\d{1,2}):(\d\d)\b", lambda m: f" {_int_words(int(m.group(1)))} "
               + (f"oh {ONES[int(m.group(2))]}" if m.group(2)[0] == "0" else _int_words(int(m.group(2)))) + " ", t)
    t = re.sub(r"\b1/(\d+)(?:th)?\b", lambda m: " one " + _ordinal_words(int(m.group(1))).removeprefix("one ") + " ", t)  # "1/1000"
    t = re.sub(r"(?<=\d)x\b", " times", t)                                    # "10x faster"
    t = re.sub(r"(?<!\d)(\d+)'s\b", lambda m: " " + _int_words(int(m.group(1))) + "'s", t)   # "b 1's" is "b one's"
    t = re.sub(r"\b(\d+)s\b", r"\1 s", t)                                     # "1900s"
    t = re.sub(r"\b(\d+)(?:st|nd|rd|th)\b", lambda m: " " + _ordinal_words(int(m.group(1))) + " ", t)
    t = re.sub(r"(?<![\d.])\.(\d+)", lambda m: " point " + " ".join(ONES[int(d)] for d in m.group(1)) + " ", t)
    # a minus sign only where no letter or digit stands before it ("SGP-4" is "S G P four")
    t = re.sub(r"(?:(?<![\w])-)?\d[\d,]*(?:\.\d+)?", lambda m: " " + _num_words(m.group(0)) + " ", t)
    t = re.sub(r"[^a-z' ]+", " ", t)
    t = re.sub(r"\b(" + "|".join(_NUMBER_WORDS) + r") and a half\b", r"\1 point five", t)
    t = re.sub(r"\b(hundred|thousand)s\b", r"\1 s", t)                         # "nineteen hundreds"
    words = t.split()
    # Single letters spelled out ("a b n") and run together by the recogniser
    # ("abn") are the same thing: compare letter sequences without spaces.
    out, buf = [], ""
    for k, w in enumerate(words):
        nxt = words[k + 1] if k + 1 < len(words) else ""
        # "a" and "i" are words, unless a letter follows ("a k f" is the symbol A K F)
        # and "a hundred" is a number ("Q a hundred times")
        if len(w) == 1 and (w not in {"a", "i"} or buf or len(nxt) == 1) and not (w == "a" and nxt in ("hundred", *_SCALE)):
            buf += w
            continue
        if buf:
            out.append(buf)
            buf = ""
        out.append(w)
    if buf:
        out.append(buf)
    return [_canon(w) for w in _numbers(out)]


def read_vtt(path: Path) -> list[tuple[float, float, str]]:
    def sec(t):
        h, m, s = t.split(":")
        return int(h) * 3600 + int(m) * 60 + float(s)
    cues = []
    for block in path.read_text().split("\n\n")[1:]:
        lines = block.strip().splitlines()
        if len(lines) >= 2 and "-->" in lines[0]:
            a, b = (sec(x.strip()) for x in lines[0].split("-->"))
            cues.append((a, b, " ".join(lines[1:])))
    return cues


def load_audio(mp4: Path, rate: int) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-ac", "1", "-ar", str(rate), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def signal_checks(x: np.ndarray, rate: int) -> dict:
    clip_idx = np.flatnonzero(np.abs(x) > 0.985)
    d = np.abs(np.diff(x))
    win = int(0.01 * rate)
    # local RMS around each sample (10 ms window)
    rms = np.sqrt(np.convolve(x * x, np.ones(win) / win, mode="same"))[1:]
    click = np.flatnonzero((d > 0.25) & (d > 8 * (rms + 1e-3)))
    def group(idx):
        out, last = [], -10.0
        for i in idx:
            t = i / rate
            if t - last > 0.05:
                out.append(round(t, 2))
            last = t
        return out
    return {"clipping": group(clip_idx), "clicks": group(click), "peak": float(np.abs(x).max())}


def envelope(x: np.ndarray, rate: int, win_s: float = 0.01) -> np.ndarray:
    w = int(win_s * rate)
    n = len(x) // w
    return np.sqrt(np.mean(x[:n * w].reshape(n, w) ** 2, axis=1))


def clip_signal_checks(x: np.ndarray, rate: int) -> list[str]:
    """Defects inside one narration clip (10 ms frames):
    - hiccup: a short burst of sound (< 90 ms) with silence (>= 120 ms) on both sides
      (typically a detached sentence-final consonant); not a short word after a
      pause of 250 ms or more that the next word follows within 250 ms
    - abrupt edge: speech that starts or stops at full level, next to digital silence
    - step: a sample-to-sample jump far above the local level (a click)"""
    out = []
    env = envelope(x, rate)
    on = env > 0.012
    i, n = 0, len(on)
    runs = []
    while i < n:
        if on[i]:
            j = i
            while j < n and on[j]:
                j += 1
            runs.append((i, j))
            i = j
        else:
            i += 1
    for k, (a, b) in enumerate(runs):
        gap_before = a - (runs[k - 1][1] if k else 0)
        gap_after = (runs[k + 1][0] if k + 1 < len(runs) else n) - b
        if b - a < 9 and gap_before >= 12 and gap_after >= 12 and env[a:b].max() > 0.03:
            if gap_before >= 25 and gap_after < 25:
                # A short word that starts a phrase after a pause ("A", "The", "With"),
                # followed by a soft onset. 33 of 38 "hiccups" of the 2026-12-11
                # re-render were this; a detached final consonant has the long gap after it.
                continue
            out.append(f"hiccup at {a / 100:.2f}s ({(b - a) * 10} ms)")
    w = int(0.005 * rate)
    for k in range(1, len(x) // w - 1):
        cur = np.sqrt(np.mean(x[k * w:(k + 1) * w] ** 2))
        prev = np.sqrt(np.mean(x[(k - 1) * w:k * w] ** 2))
        nxt = np.sqrt(np.mean(x[(k + 1) * w:(k + 2) * w] ** 2))
        if prev < 1e-4 and cur > 0.05:
            out.append(f"abrupt start at {k * w / rate:.2f}s")
        if nxt < 1e-4 and cur > 0.05:
            out.append(f"abrupt stop at {(k + 1) * w / rate:.2f}s")
    d = np.abs(np.diff(x))
    loc = np.sqrt(np.convolve(x * x, np.ones(w) / w, mode="same"))[1:]
    steps = np.flatnonzero((d > 0.2) & (d > 10 * (loc + 2e-3)))
    if len(steps):
        out.append(f"step/click at {steps[0] / rate:.3f}s ({len(steps)} samples)")
    if np.abs(x).max() > 0.95:
        out.append(f"peak {np.abs(x).max():.3f}")
    return out


def words_in_cue(words, cues):
    """Assign each recognised word to one cue, by the word's midpoint. Each cue
    owns the time from the end of the previous cue to the start of the next one,
    so early or late word timestamps after a pause do not count as cut-offs."""
    owned = [[] for _ in cues]
    bounds = [(cues[i - 1][1] if i else -1e9, cues[i + 1][0] if i + 1 < len(cues) else 1e9) for i in range(len(cues))]
    for s, e, w in words:
        mid = 0.5 * (s + e)
        best = None
        for i, (a, b, _) in enumerate(cues):
            lo, hi = bounds[i]
            if lo <= mid <= hi or a <= mid <= b:
                d = 0 if a <= mid <= b else min(abs(mid - a), abs(mid - b))
                if best is None or d < best[0]:
                    best = (d, i)
        if best is not None:
            owned[best[1]].append(w)
    return owned


def _spoken(text: str) -> str:
    """Written forms the voice speaks differently ("atan2" -> "two-argument arc
    tangent"), as in gnclab.lecture_anim.SPOKEN."""
    try:
        from gnclab.lecture_anim import BACKEND, SPOKEN, phonon_symbols_plain
    except ImportError:
        return text
    if BACKEND == "phonon":
        text = phonon_symbols_plain(text)
    for k, v in sorted(SPOKEN.items(), key=lambda kv: -len(kv[0])):
        if k[0].isalnum() and k[-1].isalnum():
            text = re.sub(rf"(?<![\w-]){re.escape(k)}(?![\w-])", v, text)
        else:
            text = text.replace(k, v)
    return text


def compare(text: str, heard: str) -> dict | None:
    ref, hyp = normalize(_spoken(text)), normalize(heard)
    sm = difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False)
    ratio = sm.ratio()
    ops = [op for op in sm.get_opcodes() if op[0] != "equal"
           and not _equivalent(ref[op[1]:op[2]], hyp[op[3]:op[4]], ref[op[2]] if op[2] < len(ref) else "")]
    cut_start = bool(ref) and bool(ops) and ops[0][1] == 0 and ops[0][0] in ("delete", "replace")
    cut_end = bool(ref) and bool(ops) and ops[-1][2] == len(ref) and ops[-1][0] in ("delete", "replace")
    if ops:
        diffs = [f"{op}: '{' '.join(ref[i1:i2])}' -> '{' '.join(hyp[j1:j2])}'" for op, i1, i2, j1, j2 in ops]
        return {"ratio": round(ratio, 2), "cut_start": cut_start, "cut_end": cut_end, "text": text,
                "heard": " ".join(heard.split()), "diffs": diffs}
    return None


# Spelling variants of the same spoken words (recogniser output vs. script).
_SAME = [{"grey", "gray"}, {"metres", "meters"}, {"kilometres", "kilometers"}, {"metre", "meter"},
         {"centre", "center"}, {"sine", "sign"}, {"arcsecond", "arc second"}, {"arcseconds", "arc seconds"},
         {"ok", "okay"}, {"row", "rho"}, {"rows", "rhos"},
         # Recogniser ambiguities, verified 2026-12-01: the control sentence "Only r and B
         # change." is transcribed as "r in B" too, so these pairs are not audio defects.
         {"in", "and"}, {"n", "in"}, {"n", "and"}, {"n", "end"}, {"b", "be"},
         {"axis", "access"}, {"#2", "too"}, {"g's", "gs"}, {"arrow's", "arrows"},
         # 2026-12-11 re-render: "an equilibrium" heard as "in", "Ares one" written "Ares I"
         {"an", "in"}, {"#1", "i"}]


def _equivalent(a: list[str], b: list[str], following: str = "") -> bool:
    """True if the ref words ``a`` and the heard words ``b`` sound the same.
    ``following`` is the ref word after ``a``."""
    if " ".join(a).replace(" ", "") == " ".join(b).replace(" ", ""):
        return True
    if a and b and all(w.startswith("#") or w == "point" for w in a + b):
        # the same digits, grouped differently: "two four five one" = "2451",
        # "zero point six zero point eight" = "0.6 0.8", "15.583" = "15 point 58 3"
        ra, rb = ("".join("." if w == "point" else w[1:] for w in x) for x in (a, b))
        if ra == rb:
            return True
        # a clock time: "two thirty" heard as "2.30"
        if len(a) > 1 and len(b) == 1 and re.fullmatch(r"\d+\.\d\d", rb) and ra == rb.replace(".", ""):
            return True
    if len(a) == 1 and len(b) == 1:
        # A final consonant that merges into the same sound at the start of the next
        # word: "mean sidereal" heard as "means sidereal", "stays zero" as "stay zero",
        # "flip the" as "flipped the".
        short, long_ = sorted((a[0], b[0]), key=len)
        extra = long_[len(short):] if long_.startswith(short) else ""
        if extra == short[-1:] + "ed":            # "flip" / "flipped"
            extra = "ed"
        if following.startswith("#"):              # "#0.6" is said "zero point six"
            following = "point" if following[1:2] == "." else _num_words(following[1:])
        if extra in ("s", "es") and following[:1] in ("s", "z"):
            return True
        if extra in ("d", "ed", "t") and following[:1] in ("t", "d"):
            return True
    return any(" ".join(a) in s and " ".join(b) in s for s in _SAME)


def _model(model_dir):
    from faster_whisper import WhisperModel
    return WhisperModel("small.en", device="cpu", compute_type="int8", download_root=model_dir)


# Names and rare terms in the narration that the voice reads without a lexicon entry. Without
# them the recogniser writes "Valado", "Allen", "Waba" for a correct reading.
NAMES = ("Vallado", "Allan", "Wahba", "Shuster", "Ackermann", "Hohmann", "Masten", "LADEE", "Clopper",
         "Bierman", "Van Loan", "Clohessy", "Malyuta", "Markley", "Julian", "osculating", "apogee", "perigee",
         "bi-elliptic")


def _names_prompt() -> str:
    """Proper names from the lecture lexicon. The recogniser cannot know them;
    giving the spelling avoids false alarms like "Crassidis" -> "Crocetus"."""
    from gnclab.lecture_anim import LEXICON
    names = [k for k in LEXICON if k[:1].isupper() and not k.startswith("ltr")]
    return ", ".join(names + [n for n in NAMES if n not in names]) + "."


def _transcribe(model, audio16: np.ndarray, prompt: str | None = None):
    prompt = prompt or _names_prompt()
    segments, _ = model.transcribe(audio16, word_timestamps=True, beam_size=5, language="en",
                                   condition_on_previous_text=False, vad_filter=False, initial_prompt=prompt)
    return [(w.start, w.end, w.word) for s in segments for w in (s.words or [])]


def speech_check(mp4: Path, cues, model_dir: str | None) -> list[dict]:
    """Whole-lecture check: what a listener hears in each cue's time slot."""
    model = _model(model_dir)
    audio16 = load_audio(mp4, 16000)                     # ffmpeg decode avoids PyAV issues
    words = _transcribe(model, audio16)
    owned = words_in_cue(words, cues)
    # A word at a cue boundary can get a timestamp in the neighbouring cue.
    # Move a first/last heard word to the neighbour when that makes both match.
    for i in range(len(cues) - 1):
        ref_next = normalize(cues[i + 1][2])
        ref_this = normalize(cues[i][2])
        if owned[i] and ref_next and normalize(owned[i][-1]) == ref_next[:1] and \
                normalize("".join(owned[i][-1:]))[-1:] != ref_this[-1:]:
            owned[i + 1].insert(0, owned[i].pop())
        elif owned[i + 1] and ref_this and normalize(owned[i + 1][0]) == ref_this[-1:] and \
                normalize(owned[i + 1][0])[:1] != ref_next[:1]:
            owned[i].append(owned[i + 1].pop(0))
    problems = []
    for (a, b, text), heard in zip(cues, owned):
        pr = compare(text, "".join(heard))
        if pr:
            # Second hearing: the cue's time slot on its own. Long transcriptions
            # sometimes skip a passage or shift words; a real defect persists.
            seg = audio16[max(0, int((a - 0.3) * 16000)):int((b + 0.4) * 16000)]
            pr = compare(text, "".join(w for _, _, w in _transcribe(model, seg)))
        if pr:
            problems.append({"time": round(a, 1), **pr})
    return problems


def clip_check(narration: list[dict], wav_dir: Path, model_dir: str | None) -> list[dict]:
    """Per-clip check: every narration clip transcribed on its own (with 0.3 s
    of silence around it) and checked for signal defects."""
    import wave
    model = _model(model_dir)
    out = []
    for item in narration:
        with wave.open(str(wav_dir / item["wav"]), "rb") as r:
            rate = r.getframerate()
            x = np.frombuffer(r.readframes(r.getnframes()), np.int16).astype(np.float32) / 32768
        sig = clip_signal_checks(x, rate)
        x16 = np.interp(np.arange(0, len(x), rate / 16000), np.arange(len(x)), x).astype(np.float32)
        x16 = np.concatenate([np.zeros(4800, np.float32), x16, np.zeros(4800, np.float32)])
        pr = compare(item["text"], "".join(w for _, _, w in _transcribe(model, x16)))
        if pr or sig:
            out.append({"time": item.get("start"), "tone": item.get("tone"), "wav": item["wav"],
                        "signal": sig, **(pr or {"text": item["text"], "diffs": []})})
    return out


def overlap_check(cues) -> list[float]:
    return [round(cues[i][0], 2) for i in range(1, len(cues)) if cues[i][0] < cues[i - 1][1] - 0.01]


def _fmt_t(t):
    return "?" if t is None else f"{t // 60:.0f}:{t % 60:04.1f}"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="python -m gnclab.audio_audit", description=__doc__.split("\n\n")[0])
    p.add_argument("mp4", type=Path, nargs="?", help="rendered lecture (needs the .vtt beside it)")
    p.add_argument("--clips", type=Path, help="narration JSON (list or lecture .json with 'narration'); "
                                               "checks each cached clip on its own")
    p.add_argument("--wav-dir", type=Path, help="folder of the cached clips (default: the cache of the active voice)")
    p.add_argument("--model-dir")
    p.add_argument("--json", type=Path, help="write the full report here")
    a = p.parse_args(argv)
    report, bad = {}, False
    if a.clips:
        data = json.loads(a.clips.read_text())
        narration = data["narration"] if isinstance(data, dict) else data
        if a.wav_dir is None:
            import os
            from gnclab.paths import repo_root
            from gnclab.lecture_anim import BACKEND
            if BACKEND in ("qwen", "phonon"):
                a.wav_dir = Path(os.environ.get("GNCLAB_TTS_CACHE", repo_root() / f"lectures/build/{BACKEND}-cache"))
            else:
                a.wav_dir = Path(os.environ.get("GNCLAB_KOKORO", repo_root() / "lectures/build/kokoro")) / "cache"
        clips = clip_check(narration, a.wav_dir, a.model_dir)
        report["clips"] = clips
        print(f"{a.clips.name}: {len(narration)} clips, {len(clips)} with problems")
        for c in clips:
            print(f"   {_fmt_t(c['time'])} [{c['tone']}] {c['text'][:70]}")
            for d in c["signal"] + c["diffs"][:3]:
                print(f"        {d}")
        bad = bad or bool(clips)
    if a.mp4:
        cues = read_vtt(a.mp4.with_suffix(".vtt"))
        x = load_audio(a.mp4, 44100)
        sig = signal_checks(x, 44100)
        ov = overlap_check(cues)
        speech = speech_check(a.mp4, cues, a.model_dir)
        report.update({"file": str(a.mp4), "cues": len(cues), **sig, "overlaps": ov, "speech_problems": speech})
        print(f"{a.mp4.name}: {len(cues)} cues, peak {sig['peak']:.3f}, clipping at {len(sig['clipping'])} places, "
              f"clicks at {len(sig['clicks'])} places, overlaps {len(ov)}, speech problems {len(speech)}")
        for t in sig["clicks"][:20]:
            print(f"   click at {_fmt_t(t)}")
        for pr in speech:
            flags = ("CUT-START " if pr["cut_start"] else "") + ("CUT-END " if pr["cut_end"] else "")
            print(f"   {_fmt_t(pr['time'])}  sim {pr['ratio']}  {flags}| {pr['text'][:70]}")
            for d in pr["diffs"][:3]:
                print(f"        {d}")
        bad = bad or bool(sig["clipping"] or sig["clicks"] or ov or speech)
    if a.json:
        a.json.write_text(json.dumps(report, indent=1))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
