#!/usr/bin/env python3
"""Draw the desktop app's icons from the ADCS Academy icon (desktop/icon.svg).

desktop/icon.svg is a copy of site/icons/icon.svg of the gnclab-lectures
repository, which its tools/make_icons.py draws: the same icon as the
Android app and the logo in the README (docs/img/adcs-academy-logo.svg).
When the icon changes there, copy the new icon.svg here and run this
script again (from the repository root):

    python desktop/make_icons.py

It writes, each as a rounded square on a transparent background:
  src-tauri/icons/32x32.png, 128x128.png, 128x128@2x.png, icon.png (512)
  src-tauri/icons/icon.ico   16 to 256 px: installer, .exe, window,
                             taskbar and shortcut icons on Windows
  ui/icon.png                the start page

Needs Node with Playwright and Chromium (require("playwright")) to draw the
SVG, and Pillow (a matplotlib dependency) for the sizes and the .ico file.
tests/test_desktop.py checks that every file comes from the same picture.
"""
from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

DESKTOP = Path(__file__).resolve().parent
SOURCE = DESKTOP / "icon.svg"
ICONS = DESKTOP / "src-tauri" / "icons"

MASTER = 1024          # px of the drawn picture; every file is a downscale of it
INSET = 0.04           # transparent margin around the rounded square
RADIUS = 0.18          # corner radius, part of the square's side
PNGS = {"32x32.png": 32, "128x128.png": 128, "128x128@2x.png": 256, "icon.png": 512}
UI_PNG = 256           # start page: shown at 96 CSS px, sharp on 2x screens
ICO_SIZES = (256, 64, 48, 32, 24, 16)   # Pillow keeps only sizes up to the first frame's

RENDER_JS = """
const { chromium } = require("playwright");
const fs = require("fs");
(async () => {
  const j = JSON.parse(fs.readFileSync(0, "utf8"));
  const b = await chromium.launch();
  const page = await b.newPage({ deviceScaleFactor: 1, viewport: { width: j.px, height: j.px } });
  const svg = j.svg.replace(/width="\\d+" height="\\d+"/, 'width="100%" height="100%"');
  await page.setContent(`<html><body style="margin:0;background:transparent">
    <div style="position:absolute;left:${j.inset}px;top:${j.inset}px;width:${j.side}px;height:${j.side}px;
      border-radius:${j.radius}px;overflow:hidden;line-height:0">${svg}</div></body></html>`);
  await page.screenshot({ path: j.path, omitBackground: true, clip: { x: 0, y: 0, width: j.px, height: j.px } });
  await b.close();
})().catch((e) => { console.error(e); process.exit(1); });
"""


def draw(path: Path) -> None:
    """Draw icon.svg as a rounded square, MASTER px wide, with Chromium."""
    inset = round(MASTER * INSET)
    side = MASTER - 2 * inset
    spec = {"path": str(path), "px": MASTER, "inset": inset, "side": side,
            "radius": round(side * RADIUS), "svg": SOURCE.read_text(encoding="utf-8")}
    subprocess.run(["node", "-e", RENDER_JS], input=json.dumps(spec), text=True, check=True)


def scaled(master: Image.Image, px: int) -> Image.Image:
    return master.resize((px, px), Image.Resampling.LANCZOS)


def write_png(master: Image.Image, path: Path, px: int) -> None:
    scaled(master, px).save(path, optimize=True)
    print("wrote", path.relative_to(DESKTOP.parent))


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        drawn = Path(tmp) / "master.png"
        draw(drawn)
        master = Image.open(drawn).convert("RGBA")
        master.load()
    for name, px in PNGS.items():
        write_png(master, ICONS / name, px)
    write_png(master, DESKTOP / "ui" / "icon.png", UI_PNG)
    frames = [scaled(master, px) for px in ICO_SIZES]
    ico = ICONS / "icon.ico"
    frames[0].save(ico, format="ICO", sizes=[(px, px) for px in ICO_SIZES], append_images=frames[1:])
    print("wrote", ico.relative_to(DESKTOP.parent))


if __name__ == "__main__":
    main()
