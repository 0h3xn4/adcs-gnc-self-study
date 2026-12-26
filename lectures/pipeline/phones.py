"""Does the narrator say the sounds that it should say?

The speech recogniser of narrate.py knows English, so it repairs what it hears: "A B and times" is
written as "ABN times", and a wrong letter in the name of a matrix stays unnoticed. This check has no
words. A phone recogniser (wav2vec2, trained on espeak phones, Apache-2.0) writes down the sounds, and
they are compared with the phones that the sentence should have. Sounds in symbols count strictly.

Build the model once (needs torch and transformers, about 360 MB on disk afterwards):
    python lectures/pipeline/phones.py build FOLDER
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

import numpy as np

REPO, REVISION = "facebook/wav2vec2-lv-60-espeak-cv-ft", "ae45363bf3413b374fecd9dc8bc1df0e24c3b7f4"
SHA = {"pytorch_model.bin": "3173bde9e9ce490fa0f989e413c42f25bc1820c020adc1e6b9b87025b3cfcc5e"}
WEAK = ("ɹ", "t", "d", "h", "ə")                  # sounds that connected speech drops

# Different spellings of the same sound (espeak, recogniser).
SAME = {"ɑː": "ɑ", "ɔː": "ɑ", "ɔ": "ɑ", "ɒ": "ɑ", "ɐ": "ə", "ʌ": "ə", "ᵻ": "ɪ", "iː": "i", "uː": "u", "ʊ": "u",
        "ɜː": "ɚ", "ɝ": "ɚ", "ɾ": "t", "ɡ": "g", "əl": "ə l", "ɑːɹ": "ɑ ɹ", "ɔːɹ": "ɑ ɹ", "oːɹ": "ɑ ɹ", "ɛɹ": "ɛ ɹ",
        "ɪɹ": "ɪ ɹ", "ɛː": "ɛ", "oː": "oʊ", "ʊɹ": "u ɹ", "iə": "i ə", "oɪ": "ɔɪ", "n̩": "ə n", "ʔ": "t", "aɪɚ": "aɪ ɚ"}
PAIRS = ("tʃ", "dʒ", "eɪ", "aɪ", "oʊ", "aʊ", "ɔɪ")
NEAR = {frozenset(p): c for c, ps in {
    .3: ("ɪə", "ɪi", "td", "ɚə", "uə", "ɑə", "ɛɪ", "æə", "sz", "ɚɹ", ("ɑ", "aʊ"), "ɛæ", "ðd", ("ɛ", "eɪ"), ("ɪ", "aɪ"),
         ("ɔɪ", "ɑ"), "uɑ", "nm", "ŋn", ("ʃ", "tʃ"), ("ʒ", "ʃ"))}.items() for p in ps}
NEAR_IN_SYMBOLS = {frozenset(p): c for p, c in (("td", .7), ("sz", .5), (("ɑ", "aʊ"), .5))}
NEAR_IN_SYMBOLS[frozenset("ɛæ")] = .3                # "N" with an open vowel; "and" has a d and is found by it


def same(before: str, sound: str) -> bool:
    """Two equal sounds in a row are heard as one, and so is the r of "Euler angles"."""
    return before == sound or (before, sound) == ("ɚ", "ɹ")


def wanted(ipa: str) -> list[tuple[str, bool]]:
    """(phone, inside a symbol?) of an espeak string. Symbols stand in braces."""
    out: list[tuple[str, bool]] = []
    ipa, symbol, i = re.sub(r"[ˈˌ.,?!:;]", "", ipa), False, 0
    while i < len(ipa):
        c, two = ipa[i], ipa[i:i + 2]
        if c in "{}":
            symbol = c == "{"
        elif c != " ":
            t = two if two in PAIRS or two[1:] == "ː" else c
            i += len(t) - 1
            for q in SAME.get(t, t).split():
                if out and same(out[-1][0], q):
                    out[-1] = (out[-1][0], out[-1][1] or symbol)
                else:
                    out.append((q, symbol))
        i += 1
    return out


def _swap(a: str, b: str, symbol: bool) -> float:
    return 0.0 if a == b else (NEAR_IN_SYMBOLS if symbol else NEAR).get(frozenset((a, b)), 1.0)


def align(want: list[tuple[str, bool]], heard: list[str]) -> list[tuple[int | None, int | None, float]]:
    """The cheapest alignment: (number in want, number in heard, cost), None for a sound without a partner."""
    n, m = len(want), len(heard)
    lose = [1.0 if s or p not in WEAK else .4 for p, s in want]
    D = np.zeros((n + 1, m + 1))
    D[1:, 0], D[0] = np.cumsum(lose), np.arange(m + 1)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i, j] = min(D[i - 1, j - 1] + _swap(want[i - 1][0], heard[j - 1], want[i - 1][1]),
                          D[i - 1, j] + lose[i - 1], D[i, j - 1] + 1)
    i, j, steps = n, m, []
    while i or j:
        c = _swap(want[i - 1][0], heard[j - 1], want[i - 1][1]) if i and j else 9.0
        if i and j and abs(D[i, j] - D[i - 1, j - 1] - c) < 1e-9:
            i, j = i - 1, j - 1
            steps.append((i, j, c))
        elif i and abs(D[i, j] - D[i - 1, j] - lose[i - 1]) < 1e-9:
            i -= 1
            steps.append((i, None, lose[i]))
        else:
            j -= 1
            steps.append((None, j, 1.0))
    return steps[::-1]


def compare(want: list[tuple[str, bool]], heard: list[str]) -> tuple[float, list[str]]:
    """(cost, errors) of the cheapest alignment. An error in a symbol has a star and costs double."""
    cost, errors, at = 0.0, [], 0                     # at: sounds of want that are done
    for i, j, c in align(want, heard):
        if i is None:
            symbol = (at > 0 and want[at - 1][1]) or (at < len(want) and want[at][1])
        else:
            symbol, at = want[i][1], i + 1
        cost += c * (2 if symbol else 1)
        if c >= .5:
            errors.append(f"{'-' if i is None else want[i][0]}>{'-' if j is None else heard[j]}" + ("*" if symbol else ""))
    return cost, errors


class Ear:
    """The phone recogniser."""

    def __init__(self, folder: Path | str):
        import onnxruntime as ort
        so = ort.SessionOptions()
        so.intra_op_num_threads = int(os.environ.get("GNCLAB_THREADS", "4"))
        so.enable_cpu_mem_arena = False                  # else it keeps the memory of its longest clip
        self.m = ort.InferenceSession(str(Path(folder) / "phones.onnx"), so, providers=["CPUExecutionProvider"])
        self.names = {v: k for k, v in json.loads((Path(folder) / "vocab.json").read_text(encoding="utf-8")).items()}

    def hear(self, a16k: np.ndarray) -> list[str]:
        return [q for q, _ in self.listen(a16k)]

    def listen(self, a16k: np.ndarray) -> list[tuple[str, float]]:
        """The sounds and their times in seconds."""
        x = np.pad(a16k, 1600).astype(np.float32)
        ids = self.m.run(None, {"x": ((x - x.mean()) / (x.std() + 1e-7))[None]})[0][0].argmax(-1)
        out: list[tuple[str, float]] = []
        for k, i in enumerate(ids):
            name = self.names[int(i)]
            if (k == 0 or i != ids[k - 1]) and not name.startswith("<"):
                out += [(q, max(0.0, 0.02 * k - 0.1)) for q in SAME.get(name, name).split()]      # 50 results per second
        return [x for k, x in enumerate(out) if k == 0 or not same(out[k - 1][0], x[0])]


def build(folder: Path) -> None:
    """Download the model, check it, and write it as a small ONNX file."""
    import hashlib
    import subprocess

    import torch
    from onnxruntime.quantization import QuantType, quantize_dynamic
    from transformers import Wav2Vec2ForCTC
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / "phones.onnx").exists():
        return
    raw = folder / "raw"
    raw.mkdir(exist_ok=True)
    for f in ("config.json", "vocab.json", "pytorch_model.bin"):
        subprocess.run(["curl", "-sSfL", "--retry", "5", "-o", str(raw / f),
                        f"https://huggingface.co/{REPO}/resolve/{REVISION}/{f}"], check=True)
    with open(raw / "pytorch_model.bin", "rb") as fh:
        assert hashlib.file_digest(fh, "sha256").hexdigest() == SHA["pytorch_model.bin"], "the download is not the known model"

    class Logits(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.m = Wav2Vec2ForCTC.from_pretrained(raw, attn_implementation="eager").eval()

        def forward(self, x):
            return self.m(x).logits
    torch.onnx.export(Logits(), torch.randn(1, 48000), str(raw / "big.onnx"), input_names=["x"], output_names=["logits"],
                      dynamic_axes={"x": {1: "t"}, "logits": {1: "f"}}, opset_version=17, dynamo=False)
    quantize_dynamic(raw / "big.onnx", folder / "phones.onnx", weight_type=QuantType.QInt8, op_types_to_quantize=["MatMul"])
    (raw / "vocab.json").rename(folder / "vocab.json")
    for f in raw.iterdir():
        f.unlink()
    raw.rmdir()


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "build":
        raise SystemExit(__doc__)
    build(Path(sys.argv[2]))
