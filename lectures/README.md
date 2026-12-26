# Lectures (video)

One lecture per lesson: `lectures/mNN/LN_<slug>.py`, a Manim scene. The
standard for content, length and style is `pipeline/LECTURE_BRIEF.md`.

Every lecture has a script file and is built on `gnclab/lecture_kit.py`, which
uses `gnclab/lecture_anim.py`. Next to each scene:

- `LN_<slug>.script.md`: the narration, passage by passage,
  with the source of each claim. Format: `gnclab/lecture_script.py`.
- `LN_<slug>.sources.md`: every technical claim with its source.
- `LN_<slug>.verification.md`: the independent check of those claims.

The videos are published in the separate repository
[`gnclab-lectures`](https://github.com/0h3xn4/gnclab-lectures): as files on its
`media` release and inside the Android app ADCS Academy. This keeps the
course repository small.

## Verification records

Each `LN_<slug>.verification.md` records an independent check of the
lecture: claims against the source pages, and every on-screen number
recomputed.

- **Records up to 2026-12-11** cite scratchpad scripts. These scripts were
  not kept. Each record has a note that says so. To re-check a number,
  recompute it independently.
- **New records:** keep each verification script, and cite its path in the
  record. Put the script in the private `gnclab-sources` repository, as
  `verification/mNN/LN_<slug>_chk.py`. Do not put it in this repository:
  a script that recomputes lecture numbers often re-implements workspace
  functions, and this public repository must not hold a reference
  solution (`CLAUDE.md`). A reviewer who re-runs the checks needs the
  book pages anyway, and these are also in `gnclab-sources`.
- A script must not contain book text.

## Build (maintainers)

Needs ffmpeg, a LaTeX installation (for Manim) and Python ≥ 3.11.

```bash
pip install -e ".[lectures]"
```

### Narration pack

The renderer runs no voice model. It reads a narration
pack: one audio file per passage and the time of every word
(`gnclab/narration.py`). `lectures/pipeline/narrate.py` makes the pack:

```bash
python lectures/pipeline/narrate.py lectures/m01/L1_frames_and_dcms.script.md
```

Chatterbox Turbo (`lectures/pipeline/voice_model.py`) reads whole passages. It
follows a short sample of the narrator, who agreed to it: voice, intonation,
pace and pauses. The voice file is private and not part of this repository.
A recogniser checks the sounds of every sentence against the script
(`phones.py`); a sentence with a problem is read again, and the best take
stays. What remains is listed in `report.txt` next to the pack.

`lectures/pipeline/listen.py` then listens for the words, on any computer.
`narrate.py --listened RESULT.jsonl` speaks the sentences again that it did
not understand.

The voice file and all recordings are personal data. They stay in private
storage and never go into this repository.

Preview without sound, in a few minutes (contact sheets and findings):

```bash
python lectures/pipeline/preview.py lectures/m01/L1_frames_and_dcms.py /tmp/preview --only open turn.3
```

### Voice model in the renderer (not used by the current lectures)

Lectures before December 2026 were spoken during the render. The code is
still there for a scene without a script file.

Voice (default, `GNCLAB_TTS=phonon`): Phonon 31M by Gradium (Apache-2.0),
voice "Preston" (US English). It runs through the `ptts` command-line tool in
its own environment:

```bash
python -m venv lectures/build/venv-phonon
```

```bash
lectures/build/venv-phonon/bin/pip install ptts
```

Put the files of huggingface.co/gradium/phonon-31m-en in
`lectures/build/phonon-models/phonon/`, and `voices.jsonl` plus `voices/` from
huggingface.co/gradium/phonon-voices in `lectures/build/phonon-models/phonon-voices/`.
Download them with curl from `https://huggingface.co/<repo>/resolve/main/<file>`:
the downloader in `ptts` 0.8.1 fails behind a proxy that blocks Xet. Set
`GNCLAB_PTTS` and `GNCLAB_PHONON_MODELS` if they are elsewhere, and
`GNCLAB_PHONON_VOICE` for another voice (runner-up: "Edwin", British).

Each `say` block is generated in one call, so the voice keeps one rhythm and
tone through a passage; nothing is spliced. `--rewrites none` stops the text
normaliser from reading "Sun." as "Sunday". Generation is sampled: every take
is transcribed with Whisper and checked for signal defects, and the next seed
is tried until a take is clean (at most `PHONON_TAKES`). Words the voice
mispronounces are respelled in `PHONON_RESPELL` (for example "co-sine").
On a 4-core CPU it needs about 6× real time, so a 10-minute lecture takes
about an hour. Clips are cached in `lectures/build/phonon-cache/`, so a
re-render after a visual change is fast.

Other backends: `GNCLAB_TTS=qwen` uses Qwen3-TTS 1.7B CustomVoice (Apache-2.0,
speaker "Ryan") as a worker process (`gnclab/tts_worker_qwen.py`, environment
in `lectures/build/venv-qwen`, `pip install qwen-tts soundfile`, set
`GNCLAB_QWEN_PYTHON` if elsewhere). It was dropped because the voice changed
between sentences.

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

A lecture script's class is `class Lecture(LectureTools, LectureScene)`.
`LectureTools` in `gnclab/lecture_anim.py` holds the layout check
(`_layout_check`, run after every animation; it reads the script's own
`HEAD_Y0`, `HEAD_Y1`, `CX0`, `CX1`, `CY0`, `CY1`) and the timing helpers
(`S`, `swap`, `seq`, `sent_times`, `at`, `key_after`). Fix them there, not
in the scripts. A script defines a method itself only when it needs a
different version (for example m03 L2 and L4 `play`).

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

Narration: Kokoro-82M by hexgrad (Apache-2.0) and Chatterbox Turbo by
Resemble AI (MIT), ONNX exports. Earlier backends: Phonon 31M
(gradium/phonon-31m-en) by Gradium (Apache-2.0), voice "Preston";
Qwen3-TTS-12Hz-1.7B-CustomVoice by the Qwen team, Alibaba Cloud (Apache-2.0).
Speech check: faster-whisper with Whisper small.en
(MIT).
