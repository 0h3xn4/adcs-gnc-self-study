"""Build lecture videos from Markdown lecture scripts.

Source: ``lectures/mNN/LN_<slug>.md`` (one lecture per lesson)::

    ---
    id: m01.L1
    title: Frames and direction cosine matrices
    ---

    ## Slide title
    Visible content: Markdown, inline $math$ and display $$math$$.

    ```figure
    # optional matplotlib code; the current figure becomes the slide image
    ```

    ```say
    Narration for this slide, written for the ear: no symbols, formulas
    spoken in words.
    ```

Output per lecture (in ``--out``): ``mNN/LN.mp4`` (1280x720, H.264/AAC),
``mNN/LN.vtt`` (subtitles), ``mNN/LN.jpg`` (poster) and ``mNN/LN.json``
(title, duration, slide times).

Maintainer tool. Needs ffmpeg, Node with Playwright (Chromium), the npm
packages in ``lectures/build`` (``npm install``), ``pip install -e .[lectures]``
and a Piper voice (see ``lectures/README.md``).
"""

from __future__ import annotations

import html
import json
import os
import re
import subprocess
import tempfile
import wave
from dataclasses import dataclass, field
from pathlib import Path

from gnclab.paths import repo_root

VOICE_FILE = "en_US-libritts_r-medium.onnx"
SPEAKER = 3                  # "Voice 1" chosen by the learner
SAMPLE_RATE = 22050
PAUSE_SENTENCE = 0.35        # s between sentences
PAUSE_SLIDE = 0.9            # s after the last sentence of a slide
LEAD_IN = 0.6                # s of silence before the first sentence of a slide

# Acronyms the voice should spell out letter by letter (or say in a fixed way).
SPOKEN = {
    "RK4": "R K four", "J2": "J two", "J3": "J three", "SGP4": "S G P four", "C99": "C ninety-nine",
    "CO2": "C O two", "3-DOF": "three D O F", "6-DOF": "six D O F", "1-DOF": "one D O F",
    "NASA": "NASA", "ESA": "E S A", "LiPo": "lipo", "ToF": "time of flight",
    "SO(3)": "S O three", "q4": "q four", "q1": "q one", "q2": "q two", "q3": "q three",
}
_ACRONYM = re.compile(r"\b([A-Z]{2,5})(s?)\b")
_KEEP = {"NASA", "I", "A", "OK"}


@dataclass
class Slide:
    title: str
    body: str = ""
    figure: str = ""
    say: str = ""


@dataclass
class Lecture:
    id: str
    title: str
    slides: list[Slide] = field(default_factory=list)
    source: Path | None = None


# --------------------------------------------------------------------------
# Parsing
# --------------------------------------------------------------------------

_FENCE = re.compile(r"^```(figure|say)[^\n]*\n(.*?)^```[ \t]*$", re.S | re.M)


def parse(path: Path) -> Lecture:
    text = path.read_text()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise ValueError(f"{path}: missing front matter")
    meta = dict(line.split(":", 1) for line in m.group(1).splitlines() if ":" in line)
    meta = {k.strip(): v.strip() for k, v in meta.items()}
    lec = Lecture(id=meta["id"], title=meta["title"], source=path)
    for chunk in re.split(r"^## ", text[m.end():], flags=re.M)[1:]:
        title, _, rest = chunk.partition("\n")
        slide = Slide(title=title.strip())
        for fm in _FENCE.finditer(rest):
            if fm.group(1) == "figure":
                slide.figure = fm.group(2)
            else:
                slide.say = " ".join(fm.group(2).split())
        slide.body = _FENCE.sub("", rest).strip()
        if not slide.say:
            raise ValueError(f"{path}: slide {title!r} has no narration")
        lec.slides.append(slide)
    if not lec.slides:
        raise ValueError(f"{path}: no slides")
    return lec


# --------------------------------------------------------------------------
# Slides (HTML + KaTeX -> PNG)
# --------------------------------------------------------------------------

def _md_with_math(src: str) -> str:
    import markdown

    store: list[str] = []

    def keep(m):
        store.append(m.group(0))
        return f"@@MATH{len(store) - 1}@@"

    protected = re.sub(r"\$\$.+?\$\$|\$[^$\n]+?\$", keep, src, flags=re.S)
    out = markdown.markdown(protected, extensions=["tables"])
    return re.sub(r"@@MATH(\d+)@@", lambda m: html.escape(store[int(m.group(1))], quote=False), out)


_CSS = """
:root { --ink:#13202f; --accent:#1f6feb; --muted:#5b6b7c; --bg:#ffffff; --band:#0b2545; }
* { box-sizing: border-box; }
html, body { margin:0; width:1280px; height:720px; background:var(--bg); color:var(--ink);
  font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif; overflow:hidden; }
.top { height:104px; background:var(--band); color:#fff; display:flex; align-items:center; padding:0 48px; }
.top h1 { font-size:46px; margin:0; font-weight:700; letter-spacing:0.2px; }
.body { position:absolute; top:104px; bottom:44px; left:0; right:0; padding:28px 52px 8px 52px;
  font-size:40px; line-height:1.34; display:flex; gap:36px; overflow:hidden; }
.text { flex:1 1 auto; min-width:0; }
.fig { flex:0 0 auto; display:flex; align-items:center; justify-content:center; }
.fig img { max-height:560px; max-width:680px; }
.body.figonly .fig img { max-width:1160px; }
ul, ol { margin:0.2em 0; padding-left:1.1em; } li { margin:0.28em 0; }
p { margin:0.35em 0; }
strong { color:var(--accent); }
code { font-size:0.85em; background:#eef2f7; padding:0 0.2em; border-radius:4px; }
.katex { font-size:1.08em; }
.katex-display { margin:0.45em 0; }
table { border-collapse:collapse; font-size:0.85em; } td, th { border:1px solid #c9d3df; padding:4px 12px; }
.foot { position:absolute; bottom:0; left:0; right:0; height:44px; display:flex; align-items:center;
  justify-content:space-between; padding:0 48px; font-size:18px; color:var(--muted); border-top:1px solid #e3e8ef; }
.titleslide { position:absolute; inset:0; background:var(--band); color:#fff; display:flex;
  flex-direction:column; justify-content:center; padding:0 96px; }
.titleslide .kicker { font-size:30px; color:#9cc3ff; margin-bottom:18px; }
.titleslide h1 { font-size:64px; margin:0 0 28px 0; line-height:1.15; }
.titleslide .sub { font-size:26px; color:#c8d6e5; }
"""


def _slide_html(lec: Lecture, i: int, fig_png: str | None, assets: Path) -> str:
    s = lec.slides[i]
    katex = assets / "node_modules" / "katex" / "dist"
    head = (f'<meta charset="utf-8"><link rel="stylesheet" href="{(katex / "katex.min.css").as_uri()}">'
            f"<style>{_CSS}</style>"
            f'<script src="{(katex / "katex.min.js").as_uri()}"></script>'
            f'<script src="{(katex / "contrib" / "auto-render.min.js").as_uri()}"></script>')
    mod, les = lec.id.split(".")
    if i == 0:
        main = (f'<div class="titleslide"><div class="kicker">gnclab · Module {mod[1:]} · Lesson {les[1:]}</div>'
                f"<h1>{html.escape(lec.title)}</h1>"
                f'<div class="sub">{_md_with_math(s.body) if s.body else ""}</div></div>')
    else:
        text = _md_with_math(s.body) if s.body else ""
        fig = f'<div class="fig"><img src="{Path(fig_png).as_uri()}"></div>' if fig_png else ""
        cls = "body figonly" if fig and not text else "body"
        main = (f'<div class="top"><h1>{html.escape(s.title)}</h1></div>'
                f'<div class="{cls}">' + (f'<div class="text">{text}</div>' if text else "") + f"{fig}</div>"
                f'<div class="foot"><span>{html.escape(lec.id)} · {html.escape(lec.title)}</span>'
                f"<span>{i}/{len(lec.slides) - 1}</span></div>")
    script = ("<script>document.addEventListener('DOMContentLoaded',()=>{renderMathInElement(document.body,"
              "{delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}],"
              "throwOnError:true});document.fonts.ready.then(()=>{window.__slideReady=true;});});</script>")
    return f"<!doctype html><html><head>{head}</head><body>{main}{script}</body></html>"


def _render_figure(code: str, png: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    plt.close("all")
    plt.rcParams.update({"font.size": 15, "axes.titlesize": 16, "figure.dpi": 100})
    ns = {"np": np, "plt": plt}
    exec(compile(code, f"<figure {png.name}>", "exec"), ns)  # lecture source is trusted repo content
    fig = plt.gcf()
    fig.savefig(png, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close("all")


# --------------------------------------------------------------------------
# Narration
# --------------------------------------------------------------------------

def speakable(text: str) -> str:
    for k, v in SPOKEN.items():
        text = re.sub(rf"(?<![\w-]){re.escape(k)}(?![\w-])", v, text)

    def spell(m):
        word, plural = m.group(1), m.group(2)
        if word in _KEEP:
            return m.group(0)
        return " ".join(word) + ("s" if plural else "")

    text = _ACRONYM.sub(spell, text)
    return text.replace("≈", " approximately ").replace("°", " degrees").replace("%", " percent")


def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", text.strip())
    return [p.strip() for p in parts if p.strip()]


class Narrator:
    def __init__(self, voice_path: Path):
        from piper import PiperVoice
        from piper.config import SynthesisConfig

        self.voice = PiperVoice.load(str(voice_path))
        self.cfg = SynthesisConfig(speaker_id=SPEAKER, length_scale=1.05)

    def pcm(self, text: str) -> bytes:
        with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
            with wave.open(tmp.name, "wb") as w:
                self.voice.synthesize_wav(speakable(text), w, syn_config=self.cfg)
            with wave.open(tmp.name, "rb") as r:
                assert r.getframerate() == SAMPLE_RATE, r.getframerate()
                return r.readframes(r.getnframes())


def _silence(seconds: float) -> bytes:
    return b"\x00\x00" * int(round(seconds * SAMPLE_RATE))


def _ts(t: float) -> str:
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}"


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------

def _run(cmd: list[str], **kw) -> None:
    subprocess.run(cmd, check=True, **kw)


def build(src: Path, out_dir: Path, narrator: Narrator, assets: Path) -> dict:
    lec = parse(src)
    mod, les = lec.id.split(".")
    dest = out_dir / mod
    dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmpd:
        tmp = Path(tmpd)
        jobs, segments, cues, slide_times = [], [], [], []
        t = 0.0
        for i, s in enumerate(lec.slides):
            fig_png = None
            if s.figure:
                fig_png = tmp / f"fig{i:02d}.png"
                _render_figure(s.figure, fig_png)
            html_path = tmp / f"s{i:02d}.html"
            html_path.write_text(_slide_html(lec, i, str(fig_png) if fig_png else None, assets))
            jobs.append({"html": str(html_path), "png": str(tmp / f"s{i:02d}.png")})

            audio = bytearray(_silence(LEAD_IN))
            start = t
            cursor = t + LEAD_IN
            for sent in sentences(s.say):
                pcm = narrator.pcm(sent)
                dur = len(pcm) / 2 / SAMPLE_RATE
                cues.append((cursor, cursor + dur, sent))
                audio += pcm + _silence(PAUSE_SENTENCE)
                cursor += dur + PAUSE_SENTENCE
            audio += _silence(PAUSE_SLIDE)
            wav = tmp / f"s{i:02d}.wav"
            with wave.open(str(wav), "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(SAMPLE_RATE)
                w.writeframes(bytes(audio))
            dur = len(audio) / 2 / SAMPLE_RATE
            t += dur
            slide_times.append({"title": s.title or lec.title, "start": round(start, 2)})
            segments.append((tmp / f"s{i:02d}.png", wav, tmp / f"seg{i:02d}.mp4"))

        jobs_file = tmp / "jobs.json"
        jobs_file.write_text(json.dumps(jobs))
        res = subprocess.run(["node", str(assets / "render.mjs"), str(jobs_file)],
                             cwd=assets, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(res.stderr)
        warnings = [ln for ln in res.stderr.splitlines() if ln.startswith("WARNING")]

        for png, wav, seg in segments:
            _run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "5", "-i", str(png),
                  "-i", str(wav), "-c:v", "libx264", "-tune", "stillimage", "-preset", "slow",
                  "-crf", "30", "-pix_fmt", "yuv420p", "-vf", "scale=1280:720:flags=lanczos",
                  "-r", "5", "-g", "50", "-c:a", "aac", "-b:a", "64k", "-ac", "1", "-ar", "44100",
                  "-shortest", str(seg)])
        concat = tmp / "concat.txt"
        concat.write_text("".join(f"file '{seg}'\n" for _, _, seg in segments))
        mp4 = dest / f"{les}.mp4"
        _run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
              "-c", "copy", "-movflags", "+faststart", str(mp4)])
        _run(["ffmpeg", "-v", "error", "-y", "-i", str(segments[0][0]), "-vf", "scale=640:360",
              "-q:v", "4", str(dest / f"{les}.jpg")])

    vtt = ["WEBVTT", ""]
    for a, b, txt in cues:
        vtt += [f"{_ts(a)} --> {_ts(b)}", txt, ""]
    (dest / f"{les}.vtt").write_text("\n".join(vtt))
    meta = {"id": lec.id, "title": lec.title, "duration": round(t, 1), "slides": slide_times,
            "video": f"{mod}/{les}.mp4", "subtitles": f"{mod}/{les}.vtt", "poster": f"{mod}/{les}.jpg",
            "size_bytes": mp4.stat().st_size, "warnings": warnings}
    (dest / f"{les}.json").write_text(json.dumps(meta, indent=1))
    return meta


def sources(module: str | None = None, only: str | None = None) -> list[Path]:
    base = repo_root() / "lectures"
    paths = sorted(base.glob(f"{module or 'm[0-9][0-9]'}/L*.md"))
    if only:
        paths = [p for p in paths if parse(p).id == only]
    return paths


def main(argv: list[str] | None = None) -> int:
    import argparse

    p = argparse.ArgumentParser(prog="python -m gnclab.lectures", description=__doc__.split("\n\n")[0])
    p.add_argument("--out", required=True, type=Path, help="output folder (e.g. the gnclab-lectures checkout)")
    p.add_argument("--module")
    p.add_argument("--only", help="one lecture id, e.g. m01.L1")
    p.add_argument("--voice", type=Path,
                   default=Path(os.environ.get("GNCLAB_VOICE", repo_root() / "lectures/build/voices" / VOICE_FILE)))
    a = p.parse_args(argv)
    assets = repo_root() / "lectures" / "build"
    narrator = Narrator(a.voice)
    for src in sources(a.module, a.only):
        meta = build(src, a.out, narrator, assets)
        print(f"{meta['id']}: {meta['duration'] / 60:.1f} min, {meta['size_bytes'] / 1e6:.1f} MB"
              + (f"  ({len(meta['warnings'])} overflow warnings)" if meta["warnings"] else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
