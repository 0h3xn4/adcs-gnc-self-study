"""Explorer sliders name their unit, and matrix values reach the learner as text (AUD-14)."""

import importlib
import inspect
import re

import pytest

pytest.importorskip("ipywidgets")
matplotlib = pytest.importorskip("matplotlib")
matplotlib.use("Agg")

import ipywidgets  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

VIZ_MODULES = ["gnclab.viz"] + [f"gnclab.viz_m{k:02d}" for k in range(2, 11)]

# Every slider label ends with its unit in parentheses: "(deg)", "(m/s)", or "(-)" for none.
UNIT = re.compile(r"\S.*\((?:-|[^()\s][^()]*)\)$")


def _explorers():
    """Every function in the viz modules that builds sliders with ipywidgets.interact."""
    found = []
    for name in VIZ_MODULES:
        mod = importlib.import_module(name)
        for fname, fn in inspect.getmembers(mod, inspect.isfunction):
            if fn.__module__ == name and "interact(" in inspect.getsource(fn):
                found.append(pytest.param(fn, id=f"{name.split('.')[-1]}.{fname}"))
    return found


EXPLORERS = _explorers()


def _captured_widgets(monkeypatch, explorer):
    captured = {}
    monkeypatch.setattr(ipywidgets, "interact", lambda fn, **kw: captured.update(kw))
    explorer()
    plt.close("all")
    return captured


def test_all_slider_explorers_found():
    assert len(EXPLORERS) >= 14


@pytest.mark.parametrize("explorer", EXPLORERS)
def test_every_slider_names_its_unit(monkeypatch, explorer):
    widgets = _captured_widgets(monkeypatch, explorer)
    assert widgets, "explorer built no sliders"
    for kwarg, w in widgets.items():
        assert isinstance(w, ipywidgets.ValueWidget), kwarg
        if isinstance(w, ipywidgets.Checkbox):   # a tick box has no unit, but needs a label
            assert w.description.strip(), f"{kwarg}: tick box has no label"
        else:
            assert UNIT.match(w.description), f"{kwarg}: label {w.description!r} has no unit"
        assert w.style.description_width == "initial", f"{kwarg}: long label is cut off"


@pytest.mark.parametrize("explorer", EXPLORERS)
def test_interact_keeps_the_label(explorer):
    """ipywidgets.interact must not replace the label with the Python argument name."""
    calls = {}

    def fake_interact(fn, **kw):
        calls["w"] = ipywidgets.interactive(lambda **_: None, **kw)

    mp = pytest.MonkeyPatch()
    mp.setattr(ipywidgets, "interact", fake_interact)
    try:
        explorer()
    finally:
        mp.undo()
        plt.close("all")
    for child in calls["w"].children[:-1]:
        if isinstance(child, ipywidgets.Checkbox):
            assert child.description.strip() and child.description != "count", child.description
        else:
            assert UNIT.match(child.description), child.description


MATRIX_ROW = re.compile(r"^\[\s*[+-]?\d+\.\d+(\s+[+-]?\d+\.\d+){2}\s*\]$", re.M)


def _run(monkeypatch, capsys, explorer, **values):
    texts = []
    monkeypatch.setattr(ipywidgets, "interact", lambda fn, **kw: fn(**values))
    monkeypatch.setattr(plt, "show", lambda: texts.extend(
        t.get_text() for fig in map(plt.figure, plt.get_fignums()) for ax in fig.axes for t in ax.texts))
    explorer()
    plt.close("all")
    return "\n".join(texts), capsys.readouterr().out


@pytest.mark.parametrize("module, explorer, label", [
    ("gnclab.viz", "axis_angle_explorer", "A_BN ="),
    ("gnclab.viz", "euler_explorer", "A_BN ="),
    ("gnclab.viz_m02", "inertia_explorer", "I_B (about CM, kg m^2) ="),
])
def test_matrices_are_text_not_pixels(monkeypatch, capsys, module, explorer, label):
    fn = getattr(importlib.import_module(module), explorer)
    in_image, printed = _run(monkeypatch, capsys, fn)
    assert not MATRIX_ROW.search(in_image), "matrix values are drawn into the figure"
    assert label in printed
    assert len(MATRIX_ROW.findall(printed)) >= 3
