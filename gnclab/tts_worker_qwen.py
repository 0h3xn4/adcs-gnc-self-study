"""Qwen3-TTS synthesis worker (runs in its own venv with torch + qwen-tts).

The lecture renderer (gnclab.lecture_anim) starts this script once and sends
one JSON request per line on stdin:

    {"texts": ["Sentence one.", "Sentence two."], "seed": 0, "out": ["/a.wav", "/b.wav"],
     "instruct": "Calm, clear lecture narration."}

"instruct" (optional, one string or one per text) steers the delivery; only
the 1.7B CustomVoice model supports it.

It answers one JSON line on stdout: {"ok": true, "sr": 24000} or
{"ok": false, "error": "..."}. Model and speaker come from the command line:

    python tts_worker_qwen.py Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice ryan

This file must not import gnclab (it runs in another environment).
"""

import gc
import json
import sys

import numpy as np
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel


def main() -> int:
    model_name, speaker = sys.argv[1], sys.argv[2]
    torch.set_num_threads(max(1, torch.get_num_threads()))
    model = Qwen3TTSModel.from_pretrained(model_name, device_map="cpu", dtype=torch.float32)
    print(json.dumps({"ok": True, "ready": True}), flush=True)
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            req = json.loads(line)
            torch.manual_seed(int(req.get("seed", 0)))
            with torch.inference_mode():
                wavs, sr = model.generate_custom_voice(text=req["texts"], speaker=speaker, language="English",
                                                       instruct=req.get("instruct") or None)
            for w, path in zip(wavs, req["out"]):
                sf.write(path, np.asarray(w, dtype=np.float32), sr, subtype="FLOAT")
            del wavs
            gc.collect()
            print(json.dumps({"ok": True, "sr": sr}), flush=True)
        except Exception as e:  # report and keep serving
            print(json.dumps({"ok": False, "error": f"{type(e).__name__}: {e}"}), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
