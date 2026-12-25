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

Every sentence is transcribed and compared with the script. A sentence with a
difference is tried again at other speeds; what remains is listed in
``report.txt`` next to the pack, for a person to check.

Environment: GNCLAB_KOKORO, GNCLAB_CHATTERBOX, GNCLAB_WHISPER (model folders),
GNCLAB_NARRATOR (voice file), GNCLAB_VOICE_DIR (packs).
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

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from gnclab import narration  # noqa: E402
from gnclab.lecture_script import load_script  # noqa: E402
from gnclab.paths import repo_root  # noqa: E402

SR = 24000
BUILD = repo_root() / "lectures" / "build"
BASE_VOICE = "am_michael"
SPEED = {"normal": 0.95, "plain": 0.95, "key": 0.89, "question": 0.91}
PAUSE = {".": 0.65, "?": 1.0, "!": 0.65}          # after a sentence, inside a passage (measured in the owner's reading)
COMMA = 0.27                                      # shortest pause at a comma (same recording)
LEVEL = -21.0                                     # speech level of every sentence, dBFS (RMS)
TRIES = (1.0, 0.97, 1.03, 0.94)
BATCH = 45.0                                      # s of speech in one run of the decoder
SILENCE = 4299                                    # speech token of a silence
TOKENS_MAX = 9.6                                  # s; the speech encoder reads at most 10 s at a time


# -- text to phonemes ---------------------------------------------------------

def spoken_text(text: str) -> str:
    """Script text with the course's symbols marked for the letter pronunciations."""
    from gnclab.lecture_anim import _ACRONYM, _KEEP, SPOKEN
    for k, v in {**SPOKEN, "atan2": "ltrA tan two", "WMAP": "ltrW map"}.items():
        text = re.sub(rf"(?<![\w-]){re.escape(k)}(?![\w-])", v, text) if k[0].isalnum() else text.replace(k, v)
    text = _ACRONYM.sub(lambda m: m[0] if m[1] in _KEEP else " ".join("ltr" + c for c in m[1]) + ("s" if m[2] else ""),
                        text)
    text = re.sub(r"\b(angle|cosine|sine|tangent) a\b", r"\1 ltrA", text)
    text = re.sub(r"\bof a(?=[.,?])", "of ltrA", text)               # "R three of a."
    text = re.sub(r"\b(?!(?:I|A)\b)([A-Z])\b", r"ltr\1", text)       # any other single capital
    return re.sub(r"\bA(?= ltr| [,.])", "ltrA", text)                # "A B N"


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
        self.lex = {k.lower(): v for k, v in {**LEXICON, **MORE_WORDS}.items()}
        self.rx = re.compile(r"\b(%s)\b" % "|".join(sorted(map(re.escape, self.lex), key=len, reverse=True)), re.I)
        self._tighten, self._nasal = tighten_tail, nasal_sibilant_end

    def phonemes(self, text: str) -> str:
        out, pos = [], 0
        for m in self.rx.finditer(text):
            out += [self.k.tokenizer.phonemize(text[pos:m.start()]) if text[pos:m.start()].strip() else "",
                    self.lex[m[1].lower()]]
            pos = m.end()
        out.append(self.k.tokenizer.phonemize(text[pos:]) if text[pos:].strip() else "")
        return re.sub(r"\s+([.,;:!?])", r"\1", " ".join(x.strip() for x in out if x.strip()))

    def say(self, sentence: str, tone: str, factor: float) -> np.ndarray:
        ph = self.phonemes(spoken_text(sentence))
        a, sr = self.k.create(ph, self.style, speed=SPEED[tone] * factor, is_phonemes=True)
        assert sr == SR
        return a if self._nasal(ph) else self._tighten(a)


# Words that Kokoro's phonemizer gets wrong in the new scripts (IPA).
MORE_WORDS: dict[str, str] = {
    "yaw": "jˈɔː",                                          # the recogniser hears "your" at times: the same sound
    "error quaternion": "ˈɛːɹəɹ kwətˈɜːɹniən", "error quaternions": "ˈɛːɹəɹ kwətˈɜːɹniənz",
    "Runge": "ɹˈʊŋɡə", "Runge Kutta": "ɹˈʊŋɡə kˈʊtɑː",      # without the g it was heard as "Ruma"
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
        self.narrator = Narrator(voice_file) if voice_file else None
        self.tag = hashlib.sha1(Path(voice_file).read_bytes()).hexdigest()[:8] if voice_file else BASE_VOICE
        self.cache = BUILD / "narration-sentences"
        self.cache.mkdir(parents=True, exist_ok=True)

    def _file(self, s: str, tone: str) -> Path:
        key = hashlib.sha1(f"n1|{self.tag}|{BASE_VOICE}|{SPEED[tone]}|{COMMA}|{LEVEL}|{TRIES}|"
                           f"{self.speaker.phonemes(spoken_text(s))}".encode()).hexdigest()[:16]
        return self.cache / f"{key}.npz"

    def clips(self, sents: list[str], tone: str, factor: float) -> list[np.ndarray]:
        out = [widen_commas(trim(self.speaker.say(s, tone, factor)), s) for s in sents]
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

    def retry(self, s: str, tone: str, best):
        """Other speeds for a sentence that was not understood. Keeps the best one."""
        for factor in TRIES[1:]:
            a = self.clips([s], tone, factor)[0]
            heard = self.listener.hear(a)
            probs = self.listener.problems(s, a, heard)
            if len(probs) < len(best[2]):
                best = (a, heard, probs)
            if not probs:
                break
        return best

    def passage(self, text: str, tone: str):
        """(audio, word times, problems) of one passage. Sentences are cached."""
        sents = split_sentences(text)
        files = [self._file(s, tone) for s in sents]
        new = [k for k, f in enumerate(files) if not f.exists()]
        if new:
            for k, a in zip(new, self.clips([sents[k] for k in new], tone, TRIES[0])):
                np.savez(files[k], a=a.astype(np.float32), heard="", problems="[]")
        got = [np.load(f, allow_pickle=False) for f in files]
        parts, at, t = [], [], 0.0
        for k, (s, d) in enumerate(zip(sents, got)):
            at.append(t)
            parts.append(d["a"])
            if k < len(sents) - 1:
                parts.append(np.zeros(int(PAUSE[s.rstrip("'\"")[-1]] * SR), np.float32))
            t = sum(map(len, parts)) / SR
        if new:                       # listen to the whole passage: one run, and the context prevents false alarms
            words = self.listener.hear(np.concatenate(parts))
            for k in new:
                a, x = got[k]["a"], at[k]
                y = x + len(a) / SR
                heard = [(w, max(0.0, p - x), max(0.0, q - x)) for w, p, q in words if x - 0.3 < (p + q) / 2 < y + 0.3]
                best = (a, heard, self.listener.problems(sents[k], a, heard))
                if best[2]:
                    best = self.retry(sents[k], tone, best)
                np.savez(files[k], a=best[0].astype(np.float32), heard=json.dumps(best[1]), problems=json.dumps(best[2]))
            return self.passage(text, tone)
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
    for b in script.blocks:
        if only and not any(b.id == o or b.id.split(".")[0] == o for o in only):
            continue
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
    a = p.parse_args(argv)
    if a.enroll:
        enroll(a.files, a.enroll)
        return 0
    v = os.environ.get("GNCLAB_NARRATOR")
    for f in a.files:
        write_pack(f, a.only, Path(v) if v else None)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
