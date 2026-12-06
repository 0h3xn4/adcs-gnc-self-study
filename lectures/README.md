# Lectures (video)

One lecture per lesson: `lectures/mNN/LN_<slug>.py`, a Manim scene built on
`gnclab/lecture_anim.py`. Next to each scene:

- `LN_<slug>.sources.md`: every technical claim with its source.
- `LN_<slug>.verification.md`: the independent check of those claims.

The videos are published in the separate repository `gnclab-lectures`
(GitHub Pages), so this course repository stays small.

## Build (maintainers)

Needs ffmpeg, a LaTeX installation (for Manim) and Python ≥ 3.10.

```bash
pip install -e ".[lectures]"
```

Voice: Qwen3-TTS 1.7B CustomVoice (Apache-2.0), speaker "Ryan". The model
needs torch and the `qwen-tts` package, so it runs in its own environment as a
worker process (`gnclab/tts_worker_qwen.py`):

```bash
python -m venv lectures/build/venv-qwen
```

```bash
lectures/build/venv-qwen/bin/pip install qwen-tts soundfile
```

Set `GNCLAB_QWEN_PYTHON` if that environment is elsewhere. The model downloads
from Hugging Face on first use (set `HF_HUB_DISABLE_XET=1` behind a proxy).
On a 4-core CPU it needs about 11× real time, so a 12-minute lecture takes
about 2–3 hours for the first take. Clips are cached in
`lectures/build/qwen-cache/`, so a re-render after a visual change is fast.

Each tone (`normal`, `key`, `plain`, `question`) has a delivery instruction
(`TONES` in `gnclab/lecture_anim.py`). Generation is sampled: every sentence
is transcribed with Whisper and checked for signal defects, and the next seed
is tried until a take is clean (at most `QWEN_TAKES`). A symbol with subscripts
("A B N") is spoken as "A, B N": main letter, short pause, subscripts.

Fallback voice: `GNCLAB_TTS=kokoro` uses Kokoro-82M (Apache-2.0), voice
`am_michael`. Put `model.onnx` and `voices.npz` from
huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX in `lectures/build/kokoro/`,
or set `GNCLAB_KOKORO` to that folder.

```bash
python -m gnclab.lecture_anim lectures/m01/L1_frames_and_dcms.py --out ../gnclab-lectures
```

Output per lecture (1920×1080, 30 fps): `mNN/LN.mp4`, `LN.vtt`
(subtitles), `LN.jpg` (poster), `LN.json` (chapters, citations, the
narration list, silences, style warnings).

## Audio audit (required before publishing)

Needs `faster-whisper` (model `small.en`). Two passes:

```bash
python -m gnclab.audio_audit --clips ../gnclab-lectures/m01/L1.json
```

```bash
python -m gnclab.audio_audit ../gnclab-lectures/m01/L1.mp4
```

The first pass transcribes every narration clip on its own and checks it
for detached sounds ("hiccups"), abrupt starts or stops, clicks and peaks.
The second pass checks the finished video: clipping, clicks, overlapping
cues, and what a listener hears in each subtitle's time slot. Exit code 1
means a problem. Fix the script wording or the lexicon in
`gnclab/lecture_anim.py`; known recogniser ambiguities (for example "in" and
"and" before a letter) are listed in `gnclab/audio_audit.py`.

## Credits

Narration voice: Qwen3-TTS-12Hz-1.7B-CustomVoice by the Qwen team, Alibaba
Cloud (Apache-2.0). Fallback voice: Kokoro-82M by hexgrad (Apache-2.0), ONNX
export by onnx-community. Speech check: faster-whisper with Whisper small.en
(MIT).
