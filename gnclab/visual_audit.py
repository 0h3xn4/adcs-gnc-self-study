"""Visual audit for lecture scenes (maintainers).

Runs inside the render: after every animation the scene's visible content
is checked, and every problem is reported with its time.

1. frame      - text that reaches outside the visible frame (minus a margin)
2. overlap    - two texts or formulas whose boxes overlap
3. crossing   - a line, arrow or curve that runs through a text or formula
4. empty      - narration runs while nothing but the citation is on screen

Only the state at the end of each animation is checked; objects that pass
each other during a move are not reported.
"""

from __future__ import annotations

import numpy as np
from manim import MathTex, SingleStringMathTex, Tex, Text, MarkupText, VMobject

TEXT_TYPES = (Text, MarkupText, MathTex, SingleStringMathTex, Tex)
MARGIN = 0.12          # scene units kept free at the frame edge
MIN_OVERLAP = 0.015    # scene units^2 of box intersection that count as overlap


def _visible(m) -> bool:
    fam = m.get_family()
    op = 0.0
    for x in fam:
        if isinstance(x, VMobject):
            op = max(op, float(np.max(x.get_fill_opacities()) if len(x.get_fill_opacities()) else 0),
                     float(np.max(x.get_stroke_opacities()) if len(x.get_stroke_opacities()) else 0))
    return op > 0.05 and m.width > 1e-3 and m.height > 1e-3


def _box(m):
    return (m.get_left()[0], m.get_right()[0], m.get_bottom()[1], m.get_top()[1])


def _label(m) -> str:
    for attr in ("text", "tex_string", "original_text"):
        v = getattr(m, attr, None)
        if isinstance(v, str) and v.strip():
            return " ".join(v.split())[:40]
    return type(m).__name__


def _collect(mobjects, is_3d_scene, fixed):
    """Outermost text objects and the stroked path leaves that are not text."""
    texts, paths = [], []

    def walk(m, in_fixed):
        if is_3d_scene and not in_fixed:
            return                     # 3D objects: their boxes are not screen boxes
        if isinstance(m, TEXT_TYPES):
            if _visible(m):
                texts.append(m)
            return
        if not m.submobjects:
            if isinstance(m, VMobject) and _visible(m) and m.get_stroke_width() > 0 \
                    and len(m.points) >= 4 and float(np.max(m.get_fill_opacities())) < 0.05:
                paths.append(m)
            return
        for s in m.submobjects:
            walk(s, in_fixed or (m in fixed))

    for m in mobjects:
        walk(m, (not is_3d_scene) or m in fixed)
    return texts, paths


def _inter(a, b) -> float:
    w = min(a[1], b[1]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[2], b[2])
    return w * h if w > 0 and h > 0 else 0.0


def _allowed(m) -> bool:
    """Highlight boxes and objects a scene marks with ``audit_ok = True``
    (for example a "?" placeholder over a hidden entry) may overlap on purpose."""
    return getattr(m, "audit_ok", False) or type(m).__name__ in ("SurroundingRectangle", "BackgroundRectangle", "Cross")


def _is_descendant(a, b) -> bool:
    return a in b.get_family() or b in a.get_family()


def cite_overlaps(scene, ignore=()) -> list[str]:
    """Text that touches the citation box (top right; visual audit VIS-14).
    The citation sits outside the content area, so only text that leaves
    its band (a long heading, a title) can reach it."""
    cite = getattr(scene, "_cite_mob", None)
    if cite is None or not _visible(cite):
        return []
    cl, cr, cb, ct = cite.get_left()[0], cite.get_right()[0], cite.get_bottom()[1], cite.get_top()[1]
    out = []
    for top in scene.mobjects:
        if top in ignore or not _visible(top):
            continue
        for m in top.get_family():
            if isinstance(m, TEXT_TYPES) and _visible(m):
                l, r, b, t = m.get_left()[0], m.get_right()[0], m.get_bottom()[1], m.get_top()[1]
                if l < cr and r > cl and b < ct and t > cb - 0.03:
                    out.append(f"citation: '{_label(m)}' touches the citation box")
                    break
    return out


def check_state(scene, frame_box, ignore=()) -> list[str]:
    is_3d = hasattr(scene, "add_fixed_in_frame_mobjects")
    fixed = set(getattr(scene.camera, "fixed_in_frame_mobjects", set())) if is_3d else set()
    mobs = [m for m in scene.mobjects if m not in ignore]
    texts, paths = _collect(mobs, is_3d, fixed)
    out = []
    x0, x1, y0, y1 = frame_box
    for t in texts:
        b = _box(t)
        if b[0] < x0 + MARGIN or b[1] > x1 - MARGIN or b[2] < y0 + MARGIN or b[3] > y1 - MARGIN:
            out.append(f"frame: '{_label(t)}' reaches the frame edge")
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            a, b = texts[i], texts[j]
            if _is_descendant(a, b) or _allowed(a) or _allowed(b):
                continue
            ba, bb = _box(a), _box(b)
            area = _inter(ba, bb)
            small = min((ba[1] - ba[0]) * (ba[3] - ba[2]), (bb[1] - bb[0]) * (bb[3] - bb[2]))
            if area > MIN_OVERLAP and area > 0.03 * small:
                out.append(f"overlap: '{_label(a)}' and '{_label(b)}'")
    for p in paths:
        pts = p.points[:, :2]
        if len(pts) > 400:
            pts = pts[:: len(pts) // 400]
        for t in texts:
            if _is_descendant(p, t) or _allowed(p) or _allowed(t):
                continue
            l, r, bo, to = _box(t)
            sx, sy = 0.12 * (r - l), 0.15 * (to - bo)      # inner part of the text box
            inside = (pts[:, 0] > l + sx) & (pts[:, 0] < r - sx) & (pts[:, 1] > bo + sy) & (pts[:, 1] < to - sy)
            if inside.any():
                out.append(f"crossing: a {type(p).__name__} runs through '{_label(t)}'")
    return out


class VisualAuditMixin:
    """Mixed into the lecture scenes; collects findings during the render."""

    def _visual_setup(self):
        self.visual_findings: list[dict] = []
        self._vf_seen: set[str] = set()
        self._narrating_until = -1.0

    def _visual_check(self):
        cam = self.camera
        if hasattr(cam, "frame"):
            f = cam.frame
            box = (f.get_left()[0], f.get_right()[0], f.get_bottom()[1], f.get_top()[1])
        else:
            w, h = cam.frame_width, cam.frame_height
            box = (-w / 2, w / 2, -h / 2, h / 2)
        ignore = (self._cite_mob,) if getattr(self, "_cite_mob", None) is not None else ()
        now = round(self.renderer.time, 1)
        found = check_state(self, box, ignore)
        found += cite_overlaps(self, ignore)
        if self.renderer.time < self._narrating_until - 0.3:
            content = [m for m in self.mobjects if m not in ignore and _visible(m)]
            if not content:
                found.append("empty: narration runs over an empty screen")
        for f in found:
            if f not in self._vf_seen:          # report each problem once, at its first time
                self._vf_seen.add(f)
                self.visual_findings.append({"time": now, "problem": f})
