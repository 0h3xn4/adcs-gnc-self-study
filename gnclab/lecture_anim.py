"""Animated, narrated lectures with Manim + Kokoro TTS.

A lecture is a Python file ``lectures/mNN/LN_<slug>.py`` with one class
``Lecture(LectureScene)``. Narration drives the timing::

    class Lecture(LectureScene):
        lecture_id = "m01.L1"
        title = "Frames and direction cosine matrices"

        def construct(self):
            self.title_card()
            with self.say("Every element is the cosine of an angle.",
                          cite="M&C §2.4, p. 25") as t:
                self.play(Write(formula), run_time=t.remaining)

``say`` synthesizes the sentence(s), starts the audio at the current scene
time, shows the citation in the corner, and on exit waits until the audio
has finished. ``t.remaining`` is the time left in the clip, so animations
can fill it. Subtitles (WebVTT) and the list of citations are written next
to the video.

Every ``say`` that states a fact must carry ``cite=`` (a source location
that was actually read; see docs/sources-policy.md). Pure transitions,
questions to the viewer and descriptions of what is on screen may omit it.

Render (maintainers)::

    python -m gnclab.lecture_anim lectures/m01/L1_frames_and_dcms.py --out ../gnclab-lectures
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import wave
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from manim import (DOWN, LEFT, RIGHT, UP, UL, DR, BLUE_B, GREY_B, WHITE, YELLOW, FadeIn, FadeOut,
                   MovingCameraScene, Text, ThreeDScene, VGroup, Write, config)

from gnclab.paths import repo_root

BG = "#0b1a2e"
ACCENT = "#58c4dd"
VOICE = "am_michael"            # "Voice 2", chosen by the learner
SPEED = 1.0
SR = 24000
GAP = 0.25                      # s of silence after each say() clip

# Words the default phonemizer gets wrong. Values are IPA as used by Kokoro.
LEXICON = {
    "quaternion": "kwətˈɜːɹniən", "quaternions": "kwətˈɜːɹniənz",
    "kinematics": "kˌɪnəmˈæɾɪks", "kinematic": "kˌɪnəmˈæɾɪk",
    "Jacobian": "dʒəkˈoʊbiən", "Jacobians": "dʒəkˈoʊbiənz", "covariance": "koʊvˈɛɹiəns",
    "Lyapunov": "ljəpˈuːnɑːf", "Stumpff": "ʃtˈʊmpf", "Cholesky": "ʃəlˈɛski",
    "Runge": "ɹˈʊŋə", "Kutta": "kˈʊtɑː", "Bode": "bˈoʊdi", "Crassidis": "kɹəsˈiːdɪs",
    "Shepperd": "ʃˈɛpɚd", "Rodrigues": "ɹoʊdɹˈiːɡɛs", "Euler": "ˈɔɪlɚ",
    "eigenvector": "ˈaɪɡənvˌɛktɚ", "eigenvectors": "ˈaɪɡənvˌɛktɚz",
    "eigenvalue": "ˈaɪɡənvˌæljuː", "eigenvalues": "ˈaɪɡənvˌæljuːz",
}
# Written forms that should be spoken differently (applied before phonemizing).
SPOKEN = {
    "M&C": "Markley and Crassidis", "e.g.": "for example", "i.e.": "that is", "vs.": "versus",
    "RK4": "R K four", "J2": "J two", "SGP4": "S G P four", "6-DOF": "six D O F", "3-DOF": "three D O F",
    "1-DOF": "one D O F", "§": "section ",
}
_ACRONYM = re.compile(r"\b([A-Z]{2,5})(s?)\b")
_KEEP = {"NASA", "I", "A", "OK", "LIDAR"}


def speakable(text: str) -> str:
    for k, v in SPOKEN.items():
        text = text.replace(k, v)

    def spell(m):
        w, pl = m.group(1), m.group(2)
        return m.group(0) if w in _KEEP else " ".join(w) + ("s" if pl else "")

    return _ACRONYM.sub(spell, text)


class Voice:
    """Kokoro (ONNX) with a pronunciation lexicon and an on-disk cache."""

    def __init__(self):
        from kokoro_onnx import Kokoro

        base = Path(os.environ.get("GNCLAB_KOKORO", repo_root() / "lectures/build/kokoro"))
        self.k = Kokoro(str(base / "model.onnx"), str(base / "voices.npz"))
        self.style = self.k.get_voice_style(VOICE)
        self.cache = base / "cache"
        self.cache.mkdir(parents=True, exist_ok=True)
        self._rx = re.compile(r"\b(%s)\b" % "|".join(sorted(map(re.escape, LEXICON), key=len, reverse=True)))

    def phonemes(self, text: str) -> str:
        out, pos = [], 0
        for m in self._rx.finditer(text):
            if text[pos:m.start()].strip():
                out.append(self.k.tokenizer.phonemize(text[pos:m.start()]))
            out.append(LEXICON[m.group(1)])
            pos = m.end()
        if text[pos:].strip():
            out.append(self.k.tokenizer.phonemize(text[pos:]))
        joined = " ".join(out)
        return re.sub(r"\s+([.,;:!?])", r"\1", joined)

    def wav(self, text: str) -> tuple[Path, float]:
        spoken = speakable(text)
        key = hashlib.sha1(f"{VOICE}|{SPEED}|{spoken}|{json.dumps(LEXICON, sort_keys=True)}".encode()).hexdigest()[:16]
        path = self.cache / f"{key}.wav"
        if not path.exists():
            audio, sr = self.k.create(self.phonemes(spoken), self.style, speed=SPEED, is_phonemes=True)
            assert sr == SR
            pcm = (np.clip(audio, -1, 1) * 32767).astype(np.int16)
            pcm = np.concatenate([pcm, np.zeros(int(GAP * SR), np.int16)])
            with wave.open(str(path), "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
        with wave.open(str(path), "rb") as r:
            return path, r.getnframes() / r.getframerate()


@dataclass
class Clip:
    start: float
    duration: float
    scene: "LectureScene"

    @property
    def remaining(self) -> float:
        return max(0.1, self.start + self.duration - self.scene.renderer.time)


class _LectureMixin:
    lecture_id = "m00.L0"
    title = "Untitled"
    _voice: Voice | None = None

    def setup(self):
        super().setup()
        self.camera.background_color = BG
        if _LectureMixin._voice is None:
            _LectureMixin._voice = Voice()
        self.cues: list[tuple[float, float, str]] = []
        self.citations: list[dict] = []
        self.chapters: list[dict] = []
        self._cite_mob = None

    # -- narration -------------------------------------------------------
    @contextmanager
    def say(self, text: str, cite: str | None = None):
        text = " ".join(text.split())
        path, dur = self._voice.wav(text)
        start = self.renderer.time
        self.add_sound(str(path))
        self.cues.append((start, start + dur - GAP, text))
        if cite:
            self.citations.append({"time": round(start, 1), "cite": cite, "text": text})
            self._show_cite(cite)
        yield Clip(start, dur, self)
        left = start + dur - self.renderer.time
        if left > 0.02:
            self.wait(left)

    def _show_cite(self, cite: str):
        mob = Text(cite, font_size=18, color=GREY_B).to_corner(DR, buff=0.25)
        if hasattr(self, "add_fixed_in_frame_mobjects"):
            self.add_fixed_in_frame_mobjects(mob)
        if self._cite_mob is not None:
            self.remove(self._cite_mob)
        self.add(mob)
        self._cite_mob = mob

    def clear_cite(self):
        if self._cite_mob is not None:
            self.remove(self._cite_mob)
            self._cite_mob = None

    # -- structure -------------------------------------------------------
    def chapter(self, name: str):
        """Mark a chapter (shown as a jump point in the app)."""
        self.chapters.append({"title": name, "start": round(self.renderer.time, 1)})

    def title_card(self, subtitle: str = ""):
        mod, les = self.lecture_id.split(".")
        kicker = Text(f"gnclab · Module {int(mod[1:])} · Lesson {les[1:]}", font_size=28, color=ACCENT)
        head = Text(self.title, font_size=54, weight="BOLD", color=WHITE)
        if head.width > 12.5:
            head.scale_to_fit_width(12.5)
        sub = Text(subtitle, font_size=26, color=GREY_B) if subtitle else VGroup()
        grp = VGroup(kicker, head, sub).arrange(DOWN, aligned_edge=LEFT, buff=0.35).to_edge(LEFT, buff=1.0)
        self.chapter(self.title)
        return grp

    def heading(self, text: str):
        """A section heading at the top; also marks a chapter."""
        self.chapter(text)
        return Text(text, font_size=38, weight="BOLD", color=WHITE).to_edge(UP, buff=0.4)


class LectureScene(_LectureMixin, MovingCameraScene):
    pass


class Lecture3DScene(_LectureMixin, ThreeDScene):
    pass


# ----------------------------------------------------------------------------
# Render driver
# ----------------------------------------------------------------------------

def _ts(t: float) -> str:
    h, rem = divmod(max(t, 0.0), 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}"


def render(src: Path, out: Path, quality: str = "medium_quality") -> dict:
    import importlib.util
    import shutil
    import subprocess

    spec = importlib.util.spec_from_file_location(f"lecture_{src.stem}", src)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    cls = mod.Lecture
    lid = cls.lecture_id
    m, les = lid.split(".")
    work = repo_root() / "lectures" / "build" / "media"
    config.quality = quality
    config.media_dir = str(work)
    config.output_file = f"{m}_{les}"
    config.disable_caching = True
    config.background_color = BG
    scene = cls()
    scene.render()
    produced = Path(scene.renderer.file_writer.movie_file_path)

    dest = out / m
    dest.mkdir(parents=True, exist_ok=True)
    mp4 = dest / f"{les}.mp4"
    # Re-encode for small size and fast start on phones.
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(produced), "-c:v", "libx264", "-preset", "slow",
                    "-crf", "28", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-ac", "1",
                    "-movflags", "+faststart", str(mp4)], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "2", "-i", str(mp4), "-frames:v", "1",
                    "-vf", "scale=640:360", "-q:v", "4", str(dest / f"{les}.jpg")], check=True)
    vtt = ["WEBVTT", ""]
    for a, b, txt in scene.cues:
        vtt += [f"{_ts(a)} --> {_ts(b)}", txt, ""]
    (dest / f"{les}.vtt").write_text("\n".join(vtt))
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(mp4)], capture_output=True, text=True).stdout)
    meta = {"id": lid, "title": cls.title, "duration": round(dur, 1), "chapters": scene.chapters,
            "citations": scene.citations, "video": f"{m}/{les}.mp4", "subtitles": f"{m}/{les}.vtt",
            "poster": f"{m}/{les}.jpg", "size_bytes": mp4.stat().st_size}
    (dest / f"{les}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    shutil.rmtree(work, ignore_errors=True)
    return meta


def main(argv=None) -> int:
    import argparse

    p = argparse.ArgumentParser(prog="python -m gnclab.lecture_anim")
    p.add_argument("sources", nargs="+", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--quality", default="medium_quality", choices=["low_quality", "medium_quality", "high_quality"])
    a = p.parse_args(argv)
    for src in a.sources:
        meta = render(src, a.out, a.quality)
        print(f"{meta['id']}: {meta['duration'] / 60:.1f} min, {meta['size_bytes'] / 1e6:.1f} MB, "
              f"{len(meta['citations'])} citations")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
