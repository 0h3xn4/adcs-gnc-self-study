"""Fast silent preview of a lecture that follows a script (gnclab/lecture_kit.py).

    python lectures/pipeline/preview.py lectures/m01/L1_frames_and_dcms.py OUT_DIR [--only build turn.3]

Plays the scene at 480p and 4 frames per second with estimated word times (or
the real ones, if the narration pack exists), saves a still at the end of every
passage, puts the stills on contact sheets, and prints every finding: layout,
overlaps, late cues and long still pictures. Stills of selected chapters:
--only (the scene code of other passages is skipped).
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("GNCLAB_DRAFT", "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from manim import config  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--only", nargs="*", default=[], help="chapter or passage ids")
    a = p.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    config.pixel_width, config.pixel_height, config.frame_rate = 854, 480, 4
    config.media_dir = str(a.out / "media")
    config.disable_caching = True
    config.dry_run = True
    config.verbosity = "ERROR"
    config.progress_bar = "none"
    spec = importlib.util.spec_from_file_location("lecture_preview", a.source)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    shots = []

    class Preview(mod.Lecture):
        def _wanted(self, bid):
            return not a.only or bid in a.only or bid.split(".")[0] in a.only

        def construct(self):
            if a.only:
                for c in self.script.chapters:
                    c.blocks = [b for b in c.blocks if self._wanted(b.id)]
                self.script.chapters = [c for c in self.script.chapters if c.blocks]
            super().construct()

        def shot(self, bid, tag=""):
            self._t_shot = self.renderer.time
            self.renderer.static_image = None
            self.renderer.update_frame(self, ignore_skipping=True)
            shots.append((bid + tag, Image.fromarray(self.renderer.get_frame()).convert("RGB")))

        def passage(self, bid):
            from contextlib import contextmanager

            @contextmanager
            def run():
                with super(Preview, self).passage(bid) as t:
                    yield t
                    self.shot(bid)
            return run()

        def show(self, *args, **kw):
            super().show(*args, **kw)
            if self._lead is not None:                  # a key phrase is gone again at the end of the passage
                self.shot(self.narration[-1]["id"], " (key phrase)")

        def swap(self, new, keep=(), rt=1.0):          # also a still before a picture change inside a passage
            if shots and self.renderer.time > getattr(self, "_t_shot", 0) + 4:
                self.shot(self.narration[-1]["id"] if self.narration else "-", " (before)")
            super().swap(new, keep=keep, rt=rt)

    s = Preview()
    s.render()
    for i in range(0, len(shots), 12):
        sheet = Image.new("RGB", (3 * 640, 4 * 384), "white")
        d = ImageDraw.Draw(sheet)
        for k, (name, im) in enumerate(shots[i:i + 12]):
            x, y = (k % 3) * 640, (k // 3) * 384
            sheet.paste(im.resize((636, 358)), (x + 2, y + 22))
            d.text((x + 6, y + 4), name, fill="black")
        sheet.save(a.out / f"sheet{i // 12 + 1:02d}.jpg", quality=88)
    rep = {"minutes": round(s.renderer.time / 60, 1), "late": s.late, "stills": s.stills, "findings": s.visual_findings,
           "shots": [name for name, _ in shots]}
    (a.out / "report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False))
    print(f"{rep['minutes']} min, {len(shots)} stills")
    now = {n["start"]: n["id"] for n in s.narration}
    where = lambda t: next((v for k, v in sorted(now.items(), reverse=True) if k <= t + 0.5), "-")  # noqa: E731
    for x in s.late:
        print("LATE", x)
    for x in s.stills:
        print("STILL", where(x["from"]), x)
    for x in s.visual_findings:
        print("VISUAL", where(x["time"]), x["time"], x["problem"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
