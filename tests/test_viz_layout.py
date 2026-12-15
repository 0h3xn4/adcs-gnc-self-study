"""Figures of the "See it" cells: no text runs into other text (visual audit VIS-30 to VIS-36).

Every lesson cell that draws with gnclab.viz* runs as in the notebook (explorers at their
default slider values). Each drawn text (tick labels, axis labels, titles, legend entries,
annotations) must not cover another by more than a few percent of the smaller box. Cells
that need the learner's workspace code are left out: the stubs raise NotImplementedError.
"""

from __future__ import annotations

import contextlib
import io
import itertools
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pytest  # noqa: E402
from matplotlib.backends.backend_agg import FigureCanvasAgg  # noqa: E402
from matplotlib.text import Text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MAX_OVERLAP = 0.08   # share of the smaller text box that another text may cover


def _cells():
    out = []
    for md in sorted((ROOT / "lessons").glob("m*/*.md")):
        for k, m in enumerate(re.finditer(r"```python\n(.*?)```", md.read_text(encoding="utf-8"), re.S)):
            code = m.group(1)
            if "gnclab.viz" in code and "workspace" not in code:
                out.append(pytest.param(code, id=f"{md.parent.name}-{md.stem.split('_')[0]}-cell{k}"))
    return out


def _drawn_texts(fig):
    """(text, window box) of every text that the figure draws."""
    FigureCanvasAgg(fig)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    hidden = set()          # tick labels of ticks outside the axis range are not drawn
    for ax in fig.axes:
        for axis in [ax.xaxis, ax.yaxis] + ([ax.zaxis] if hasattr(ax, "zaxis") else []):
            scale = axis.get_transform()    # compare in the axis scale (log axes: decades)
            lo, hi = sorted(scale.transform(list(axis.get_view_interval())))
            eps = 1e-9 * max(1.0, abs(hi - lo))
            for t in axis.get_major_ticks() + axis.get_minor_ticks():
                loc = t.get_loc()
                if loc is None or not lo - eps <= scale.transform([loc])[0] <= hi + eps:
                    hidden.update((id(t.label1), id(t.label2)))
    out = []
    for t in fig.findobj(Text):
        if id(t) in hidden or not t.get_visible() or not t.get_text().strip():
            continue
        box = t.get_window_extent(renderer)
        if box.width >= 1 and box.height >= 1:
            out.append((t.get_text(), box))
    return out


def text_overlaps(fig) -> list[str]:
    found = []
    for (a, ba), (b, bb) in itertools.combinations(_drawn_texts(fig), 2):
        ix = min(ba.x1, bb.x1) - max(ba.x0, bb.x0)
        iy = min(ba.y1, bb.y1) - max(ba.y0, bb.y0)
        if ix > 1 and iy > 1:
            small = min(ba.width * ba.height, bb.width * bb.height)
            if ix * iy > MAX_OVERLAP * small:
                found.append(f"{a[:30]!r} covers {b[:30]!r} ({ix * iy / small:.0%})")
    return found


@pytest.fixture
def figures(monkeypatch):
    """Run a cell; return its figures (plt.show keeps them, explorers use default values)."""
    import ipywidgets

    shown = []

    def show(*_a, **_k):
        for n in plt.get_fignums():
            shown.append(plt.figure(n))
        plt.close("all")

    def interact(fn, **widgets):
        fn(**{k: getattr(w, "value", w) for k, w in widgets.items()})

    monkeypatch.setattr(plt, "show", show)
    monkeypatch.setattr(ipywidgets, "interact", interact)
    # matplotlib's own defaults (DejaVu Sans), as a learner has them: a system matplotlibrc
    # (another font) would change every text box
    style = matplotlib.rc_context()
    style.__enter__()
    matplotlib.style.use("default")

    def run(code):
        code = "\n".join(line for line in code.splitlines() if not line.startswith("%"))
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(code, "<cell>", "exec"), {"__name__": "__main__"})
            show()
        return shown

    yield run
    plt.close("all")
    style.__exit__(None, None, None)


@pytest.mark.parametrize("code", _cells())
def test_no_text_runs_into_other_text(figures, code):
    figs = figures(code)
    assert figs, "the cell drew no figure"
    for k, fig in enumerate(figs):
        assert not text_overlaps(fig), f"figure {k}: " + "; ".join(text_overlaps(fig))


def test_the_check_finds_crowded_3d_ticks(figures):
    """The check itself: default 3-D ticks of a small figure run into each other."""
    fig = plt.figure(figsize=(5, 5))
    ax = fig.add_subplot(projection="3d")
    ax.set(xlim=(-1, 1), ylim=(-1, 1), zlim=(-1, 1))
    assert text_overlaps(fig)
    from gnclab.viz import tidy_3d
    tidy_3d(ax)
    assert not text_overlaps(fig)
    plt.close(fig)


def test_cw_explorer_does_not_start_empty(figures):
    """VIS-35: at its default values the CW explorer shows a trajectory, not one point."""
    import numpy as np

    fig = figures("from gnclab.viz_m08 import cw_explorer\ncw_explorer()")[0]
    path = fig.axes[0].lines[0].get_xydata()
    assert np.ptp(path[:, 0]) > 100 and np.ptp(path[:, 1]) > 100   # metres


def test_sliders_fit_a_narrow_notebook():
    """VIS-37: the slider is at most 680 px, but no wider than the notebook."""
    from gnclab.viz import slider

    s = slider("x (-)", min=0, max=1, value=0.5)
    assert s.layout.width == "100%" and s.layout.max_width == "680px"
