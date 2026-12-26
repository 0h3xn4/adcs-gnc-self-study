"""Narration packs: one audio file per script passage, with word times.

A pack is a folder ``<voice dir>/mNN/LN/`` with one audio file per passage of
the lecture script (``open.1.ogg`` ...) and ``narration.json``::

    {"lecture": "m01.L1", "blocks": {"open.1": {
        "file": "open.1.ogg", "source": "recorded" | "copy", "sha": "...",
        "text": script text the audio belongs to, "said": subtitle text,
        "words": [[start, end], ...]   one pair per word of "text", in seconds
        "seconds": length }}}

The renderer only reads packs, so it needs no speech model, and it does not
matter whether a passage was read by a person or by a voice model. Packs are
made with ``lectures/pipeline/narrate.py``.

Without a pack the renderer can still make a silent draft (``GNCLAB_DRAFT=1``)
with estimated word times, to check the pictures.
"""

from __future__ import annotations

import difflib
import hashlib
import json
import os
import re
import subprocess
import wave
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from gnclab.lecture_script import Block, Script
from gnclab.paths import repo_root

SR = 24000
DRAFT_WPM = 150

# Silence before and after a passage, in seconds. A question leaves time to think.
PAUSES = {"normal": (0.0, 0.55), "plain": (0.15, 0.6), "key": (0.45, 0.9), "question": (0.15, 3.0)}


def voice_dir() -> Path:
    return Path(os.environ.get("GNCLAB_VOICE_DIR", repo_root() / "lectures" / "build" / "voice"))


def text_sha(text: str) -> str:
    return hashlib.sha1(" ".join(text.split()).encode()).hexdigest()[:12]


def norm(word: str) -> str:
    return re.sub(r"[^a-z0-9]", "", word.lower())


def align(script_words: list[str], heard: list[tuple[str, float, float]], seconds: float) -> list[tuple[float, float]]:
    """Start and end of every script word, from the words a recogniser heard.

    Words that were heard differently get times between their neighbours, in
    proportion to their length, so a cue on such a word is still close."""
    a = [norm(w) for w in script_words]
    b = [norm(w) for w, _, _ in heard]
    times: list[tuple[float, float] | None] = [None] * len(a)
    for i, j, n in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(n):
            times[i + k] = heard[j + k][1:3]
    lo = min((h[1] for h in heard), default=0.0)
    hi = max((h[2] for h in heard), default=seconds)
    i = 0
    while i < len(a):
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(a) and times[j] is None:
            j += 1
        t0 = times[i - 1][1] if i else lo
        t1 = times[j][0] if j < len(a) else hi
        t1 = max(t0, t1)
        w = np.cumsum([0] + [len(x) + 1 for x in script_words[i:j]], dtype=float)
        w = t0 + (t1 - t0) * w / w[-1]
        for k in range(i, j):
            times[k] = (float(w[k - i]), float(w[k - i + 1]))
        i = j
    out, last = [], 0.0
    for t0, t1 in times:                      # never backwards
        t0 = max(last, float(t0))
        t1 = max(t0, float(t1))
        out.append((round(t0, 3), round(t1, 3)))
        last = t0
    return out


def draft_words(text: str) -> tuple[list[tuple[float, float]], float]:
    """Estimated word times at a calm speaking pace, with pauses after sentences."""
    t, out = 0.0, []
    words = text.split()
    chars = sum(len(w) + 1 for w in words)
    per = 60 / DRAFT_WPM * len(words) / chars * 0.86
    for w in words:
        d = per * (len(w) + 1)
        out.append((round(t, 3), round(t + d, 3)))
        t += d + (0.45 if w[-1] in ".?!" else 0.18 if w[-1] == "," else 0)
    return out, round(t, 3)


def sentences(text: str) -> list[tuple[int, int]]:
    """Word ranges [i, j) of the sentences of a text."""
    words, out, i = text.split(), [], 0
    for k, w in enumerate(words):
        if re.search(r"[.!?]['\"]?$", w):
            out.append((i, k + 1))
            i = k + 1
    if i < len(words):
        out.append((i, len(words)))
    return out


@dataclass
class Passage:
    """One narrated passage, ready for the scene. Times include the leading silence."""

    block: Block
    wav: Path
    duration: float
    lead: float
    tail: float
    words: list[tuple[float, float]]
    said: str
    source: str
    _seen: dict = field(default_factory=dict)

    def when(self, phrase: str, nth: int = 1, end: bool = False) -> float:
        """Time at which ``phrase`` starts (or ends) in the clip. The phrase must be in the script text."""
        want = [norm(w) for w in phrase.split()]
        have = [norm(w) for w in self.block.text.split()]
        for i in range(len(have) - len(want) + 1):
            if have[i:i + len(want)] == want:
                nth -= 1
                if nth == 0:
                    return self.words[i + len(want) - 1][1] if end else self.words[i][0]
        raise KeyError(f"{self.block.id}: the script does not say {phrase!r}")

    def subtitles(self, limit: int = 84) -> list[tuple[float, float, str]]:
        """Subtitle cues of at most two short lines, cut at sentences, commas or words."""
        said, words = self.said.split(), self.words
        if len(said) != len(words):           # other wording than the script: spread over the clip
            t0, t1 = words[0][0], words[-1][1]
            c = np.cumsum([0] + [len(w) + 1 for w in said], dtype=float)
            c = t0 + (t1 - t0) * c / c[-1]
            words = [(float(c[i]), float(c[i + 1])) for i in range(len(said))]
        cues = []
        for i, j in sentences(self.said):
            while i < j:
                k, n = i, 0
                while k < j and n + len(said[k]) <= limit:
                    n += len(said[k]) + 1
                    k += 1
                if k < j:                     # prefer a comma in the second half of the cue
                    cut = next((q for q in range(k, i + (k - i) // 2, -1) if said[q - 1].endswith(",")), None)
                    k = cut or (k - 2 if j - k < 3 and k - i > 5 else k)
                k = max(k, i + 1)
                cues.append((words[i][0], words[k - 1][1], " ".join(said[i:k])))
                i = k
        return cues


class Narration:
    """The narrated passages of one lecture script."""

    def __init__(self, script: Script, folder: Path | None = None, draft: bool | None = None):
        self.script = script
        mod, les = script.lecture_id.split(".")
        self.folder = Path(folder) if folder else voice_dir() / mod / les
        self.draft = os.environ.get("GNCLAB_DRAFT") == "1" if draft is None else draft
        p = self.folder / "narration.json"
        self.pack = json.loads(p.read_text())["blocks"] if p.exists() else {}
        self.cache = repo_root() / "lectures" / "build" / "narration-wav"

    def missing(self) -> list[str]:
        """Passages without audio, or whose script text changed after the audio was made."""
        return [b.id for b in self.script.blocks
                if b.id not in self.pack or self.pack[b.id]["sha"] != text_sha(b.text)]

    def passage(self, block_id: str) -> Passage:
        b = self.script[block_id]
        lead, tail = PAUSES[b.tone]
        if self.draft and (block_id not in self.pack or self.pack[block_id]["sha"] != text_sha(b.text)):
            words, seconds = draft_words(b.text)
            pcm, said, src = np.zeros(int(seconds * SR), np.int16), b.text, "draft"
        else:
            if block_id in self.missing():
                raise RuntimeError(f"{self.script.lecture_id} {block_id}: no audio for this text in {self.folder}")
            e = self.pack[block_id]
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(self.folder / e["file"]), "-f", "s16le",
                                  "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
            pcm, words, said, src = np.frombuffer(raw, np.int16), e["words"], e["said"], e["source"]
        pcm = np.concatenate([np.zeros(int(lead * SR), np.int16), pcm, np.zeros(int(tail * SR), np.int16)])
        self.cache.mkdir(parents=True, exist_ok=True)
        key = hashlib.sha1(pcm.tobytes()).hexdigest()[:16]
        path = self.cache / f"{key}.wav"
        if not path.exists():
            with wave.open(str(path), "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
        return Passage(b, path, len(pcm) / SR, lead, tail,
                       [(a + lead, z + lead) for a, z in words], said, src)
