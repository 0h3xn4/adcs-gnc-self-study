"""Explorer polish from the audit low findings (AUD-32, -35, -36, -45, -48) and
the start-up time of the command line (AUD-57)."""

from __future__ import annotations

import subprocess
import sys
import warnings

import numpy as np
import pytest

pytest.importorskip("ipywidgets")
matplotlib = pytest.importorskip("matplotlib")
matplotlib.use("Agg")

import ipywidgets  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

from gnclab import viz, viz_m02, viz_m03, viz_m05, viz_m06, viz_m07  # noqa: E402
from gnclab.constants import R_EARTH  # noqa: E402


def _panel(monkeypatch, explorer):
    """The explorer's drawing function and its sliders."""
    captured = {}
    monkeypatch.setattr(ipywidgets, "interact",
                        lambda fn, **kw: captured.update(fn=fn, widgets=kw))
    explorer()
    return captured["fn"], captured["widgets"]


@pytest.fixture(autouse=True)
def _close():
    yield
    plt.close("all")


def test_conic_explorer_warns_and_stops_at_the_surface(monkeypatch):
    show, _ = _panel(monkeypatch, viz_m03.conic_explorer)
    monkeypatch.setattr(plt, "show", lambda: None)
    show(speed_ratio=0.8, fpa_deg=0.0)
    ax = plt.gcf().axes[0]
    assert "impacts Earth" in ax.get_title()
    x, y = ax.lines[0].get_data()
    r = np.hypot(x, y)
    assert np.all(r[:-1] >= R_EARTH / 1e3)       # nothing drawn inside the Earth
    plt.close("all")
    show(speed_ratio=1.0, fpa_deg=0.0)
    assert "impacts" not in plt.gcf().axes[0].get_title()


def test_bode_title_gives_gm_in_db_and_crossovers_differ_by_style(monkeypatch):
    monkeypatch.setattr(plt, "show", lambda: None)
    viz_m07.loop_plots(num=[4.0], den=[1.0, 3.0, 2.0, 0.0], title="L")
    a1 = plt.gcf().axes[0]
    assert " dB)" in a1.get_title()
    labels = [t.get_text() for t in a1.get_legend().get_texts()]
    assert labels == ["gain crossover", "phase crossover"]
    styles = {line.get_label(): line.get_linestyle() for line in a1.lines}
    assert styles["gain crossover"] != styles["phase crossover"]


def test_polhode_colours_also_differ_by_line_style(monkeypatch):
    show, widgets = _panel(monkeypatch, viz_m02.polhode_explorer)
    monkeypatch.setattr(plt, "show", lambda: None)
    show(I2=6.0, elev=20, azim=40)
    ax = plt.gcf().axes[0]
    by_colour = {}
    for line in ax.lines:
        by_colour.setdefault(line.get_color(), set()).add(line.get_linestyle())
    assert by_colour["tab:blue"] != by_colour["tab:red"]


def test_discretization_demo_names_the_unit_of_q(monkeypatch):
    monkeypatch.setattr(plt, "show", lambda: None)
    viz_m05.discretization_demo()
    labels = [t.get_text() for t in plt.gcf().axes[0].get_legend().get_texts()]
    assert any("m^2/s^3" in t for t in labels) and any("m^2/s^4" in t for t in labels)


@pytest.mark.parametrize("explorer", [viz_m02.polhode_explorer, viz_m03.elements_explorer,
                                      viz_m05.consistency_demo, viz_m06.wahba_geometry])
def test_once_slow_explorers_now_redraw_while_dragging(monkeypatch, explorer):
    """AUD-45 made these redraw on release only; they are fast now and follow the slider
    (tests/test_viz_live.py has the timing check for every explorer)."""
    _, widgets = _panel(monkeypatch, explorer)
    assert widgets and all(w.continuous_update is True for w in widgets.values())


def test_euler_explorer_explains_gimbal_lock_without_a_warning(monkeypatch, capsys):
    show, _ = _panel(monkeypatch, viz.euler_explorer)
    monkeypatch.setattr(plt, "show", lambda: None)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        show(yaw=30.0, pitch=90.0, roll=10.0)
    assert "Gimbal lock:" in capsys.readouterr().out
    show(yaw=30.0, pitch=20.0, roll=10.0)
    assert "Gimbal lock:" not in capsys.readouterr().out


def test_frame_labels_sit_at_different_radii():
    fig = plt.figure()
    ax = fig.add_subplot(projection="3d")
    viz.draw_frames(ax, np.eye(3))                  # B on top of N: worst case
    pos = {t.get_text(): np.linalg.norm(np.array(t.get_position_3d())) for t in ax.texts}
    assert pos["b1"] - pos["n1"] > 0.1


def test_command_line_starts_without_scipy_and_sympy():
    code = ("import sys, gnclab, gnclab.cli; "
            "print(sorted(m for m in ('scipy', 'sympy') if m in sys.modules))")
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                         check=True).stdout.strip()
    assert out == "[]"
    import importlib

    import gnclab
    importlib.import_module("gnclab.derive")      # the submodule shadows the name
    from gnclab import check, derive
    assert callable(check) and callable(derive)
    assert gnclab.derive("m01.D1", "...") is None
