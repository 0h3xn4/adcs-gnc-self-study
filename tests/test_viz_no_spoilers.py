"""Explorer panels must not print the answer to the lesson's "See it" question."""

import pytest

pytest.importorskip("ipywidgets")
matplotlib = pytest.importorskip("matplotlib")
matplotlib.use("Agg")

import ipywidgets  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

from gnclab import viz  # noqa: E402


def _panel_text(monkeypatch, explorer, **values):
    texts = []
    monkeypatch.setattr(ipywidgets, "interact", lambda fn, **kw: fn(**values))
    monkeypatch.setattr(plt, "show", lambda: texts.extend(
        t.get_text() for fig in map(plt.figure, plt.get_fignums()) for ax in fig.axes for t in ax.texts))
    explorer()
    plt.close("all")
    return "\n".join(texts)


def test_euler_explorer_does_not_answer_see_it(monkeypatch):
    text = _panel_text(monkeypatch, viz.euler_explorer, yaw=30.0, pitch=90.0, roll=10.0)
    assert "angles read back" in text
    for give_away in ("same amount", "does not change", "DOF", "degree of freedom", "is lost"):
        assert give_away not in text
