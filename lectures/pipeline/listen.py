"""Second listening: does a listener hear the words of the script?

    python lectures/pipeline/listen.py WHISPER_DIR OUT.jsonl VOICE_DIR/m01/L1 ...

narrate.py checks the sounds. This check hears words, in context, like a person who knows English. A small
recogniser (Whisper small.en) listens to every passage. It makes mistakes of its own, so a sentence with a
difference goes to a large one (large-v3-turbo). A line of the result is one such sentence: ``errors`` are the
differences that the large recogniser hears too. ``narrate.py --listened OUT.jsonl`` speaks those again.

It needs no voice file, so it can run on any computer.
"""
from __future__ import annotations

import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[2]), str(Path(__file__).resolve().parent)]
import narrate  # noqa: E402
from gnclab import narration  # noqa: E402
from gnclab.audio_audit import _model, _transcribe, compare  # noqa: E402

RATE = 16000
SPELL = [(r"(?<=\d) -(?=\d)", " "), (r"atalogue", "atalog"), (r"\bNm\b", "newton metres"), (r"\bdisc", "disk"), (r"\b([Bb])rak(e(?!d)|(?=ing))", r"\1reak"), (r"(?<=[Ff]avo)ur", "r"), (r"\blitre", "liter"),    # "3 -2 -1" is "three two one"
         (r"\b19([2-9])0s\b", lambda m: "nineteen " + "twenties thirties forties fifties sixties seventies eighties nineties".split()[int(m[1]) - 2]),
         (r"\b([Tt]here|[Tt]hat|[Ii]t)'s\b", r"\1 is"), (r"\b([Ww]e|[Yy]ou|[Tt]hey)'re\b", r"\1 are"), (r"\b([Yy]ou|[Ww]e)'ll\b", r"\1 will")]                       # another spelling of the same sound, or nearly
QUIET = np.zeros(RATE // 2, np.float32)


def sound(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(RATE), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def errors(said: str, heard: str) -> list[str]:
    said = narrate.reference(said)
    for old, new in SPELL:
        said, heard = re.sub(old, new, said), re.sub(old, new, heard)
    c = compare(said, heard)
    return c["diffs"] if c else []


def suspects(said: str, heard: str) -> list[tuple[int, int]]:
    """Word ranges of the sentences with a difference."""
    words = said.split()
    a, b = [narration.norm(w) for w in words], [narration.norm(w) for w in heard.split()]
    bad = {k for op, i, j, _, _ in difflib.SequenceMatcher(None, a, b, False).get_opcodes() if op != "equal"
           for k in range(max(i - 1, 0), max(j, i + 1))}
    return [(i, j) for i, j in narration.sentences(said) if not bad.isdisjoint(range(i, j))]


def main(models: str, out: str, *folders: str) -> None:
    from faster_whisper import WhisperModel
    small, large = _model(models), None
    with open(out, "w", encoding="utf-8") as f:
        for folder in map(Path, folders):
            pack = json.loads((folder / "narration.json").read_text(encoding="utf-8"))
            for k, b in pack["blocks"].items():
                a, words, times = sound(folder / b["file"]), b["said"].split(), b["words"]
                heard = " ".join(w.strip() for _, _, w in _transcribe(small, np.concatenate([QUIET, a, QUIET])))
                if not errors(b["said"], heard):
                    continue
                for i, j in suspects(b["said"], heard):
                    large = large or WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", download_root=models)
                    start = (times[i - 1][1] + times[i][0]) / 2 if i else 0
                    end = (times[j - 1][1] + times[j][0]) / 2 if j < len(times) else len(a) / RATE
                    clip = np.concatenate([QUIET, a[int(start * RATE):int(end * RATE)], QUIET])
                    parts, _ = large.transcribe(clip, beam_size=5, language="en", condition_on_previous_text=False)
                    heard, sentence = " ".join(p.text.strip() for p in parts), " ".join(words[i:j])
                    f.write(json.dumps({"lecture": pack["lecture"], "passage": k, "sentence": sentence, "heard": heard,
                                        "errors": errors(sentence, heard)}, ensure_ascii=False) + "\n")
                    f.flush()


if __name__ == "__main__":
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
