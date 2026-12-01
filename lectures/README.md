# Lectures (video)

One lecture per lesson: `lectures/mNN/LN_<slug>.md`. Each slide has visible
content (Markdown, `$math$`, `$$math$$`, optional matplotlib `figure`
block) and a `say` block with the narration, written for the ear: no
symbols, formulas spoken in words.

The videos are built by `gnclab/lectures.py` and published in the separate
repository `gnclab-lectures` (GitHub Pages), so this course repository
stays small.

## Build (maintainers)

Needs ffmpeg, Node with Playwright (Chromium) and Python ≥ 3.10.

```bash
pip install -e ".[lectures]"
```

```bash
cd lectures/build && npm install && cd ../..
```

Voice: Piper `en_US-libritts_r-medium` (CC BY 4.0, speaker 3). Download
`en_US-libritts_r-medium.onnx` and `.onnx.json` from
huggingface.co/rhasspy/piper-voices (`en/en_US/libritts_r/medium/`) into
`lectures/build/voices/`, or set `GNCLAB_VOICE` to the `.onnx` path.

```bash
python -m gnclab.lectures --out ../gnclab-lectures --only m01.L1
```

Output per lecture: `mNN/LN.mp4` (1280×720), `LN.vtt` (subtitles),
`LN.jpg` (poster), `LN.json` (title, duration, slide start times,
overflow warnings).

## Credits

Narration voice: Piper `libritts_r` model, trained on LibriTTS-R
(CC BY 4.0).
