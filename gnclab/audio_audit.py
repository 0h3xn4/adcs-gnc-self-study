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
    if n < 10:
        return ONES[n]
    if n < 20:
        return TEENS[n - 10]
    if n < 100:
        return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    if n < 1000:
        rest = n % 100
        return ONES[n // 100] + " hundred" + ("" if rest == 0 else " " + _int_words(rest))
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


def normalize(text: str) -> list[str]:
    t = text.lower().replace("°", " degrees").replace("%", " percent").replace("&", " and ")
    t = re.sub(r"(?<=\d) \.(?=\d)", ".", t)
    t = re.sub(r"(?<=\d)-(?=\d)", " ", t)          # "1-2" is "one two", not "one minus two"
    t = re.sub(r"-?\d[\d,]*(?:\.\d+)?", lambda m: " " + _num_words(m.group(0)) + " ", t)
    t = re.sub(r"[^a-z' ]+", " ", t)
    words = t.split()
    # Single letters spelled out ("a b n") and run together by the recogniser
    # ("abn") are the same thing: compare letter sequences without spaces.
    out, buf = [], ""
    for k, w in enumerate(words):
        nxt = words[k + 1] if k + 1 < len(words) else ""
        # "a" and "i" are words, unless a letter follows ("a k f" is the symbol A K F)
        if len(w) == 1 and (w not in {"a", "i"} or buf or len(nxt) == 1):
            buf += w
            continue
        if buf:
            out.append(buf)
            buf = ""
        out.append(w)
    if buf:
        out.append(buf)
    return out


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
      (typically a detached sentence-final consonant)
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
    ops = [op for op in sm.get_opcodes() if op[0] != "equal" and not _equivalent(ref[op[1]:op[2]], hyp[op[3]:op[4]])]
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
         {"axis", "access"}, {"two", "too"}, {"g's", "gs"}, {"arrow's", "arrows"}]


def _equivalent(a: list[str], b: list[str]) -> bool:
    if " ".join(a).replace(" ", "") == " ".join(b).replace(" ", ""):
        return True
    return any(" ".join(a) in s and " ".join(b) in s for s in _SAME)


def _model(model_dir):
    from faster_whisper import WhisperModel
    return WhisperModel("small.en", device="cpu", compute_type="int8", download_root=model_dir)


def _names_prompt() -> str:
    """Proper names from the lecture lexicon. The recogniser cannot know them;
    giving the spelling avoids false alarms like "Crassidis" -> "Crocetus"."""
    from gnclab.lecture_anim import LEXICON
    return ", ".join(k for k in LEXICON if k[:1].isupper() and not k.startswith("ltr")) + "."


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
