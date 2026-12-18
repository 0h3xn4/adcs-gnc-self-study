"""Every explorer follows its sliders while they move, and redraws fast enough to do so.

Burki (2026-12-16): plots must change live while a slider is dragged, not only when it
is let go. ipywidgets sends at most one slider change at a time and keeps only the
latest one while the kernel draws, so a redraw that takes T seconds shows about 1/T
pictures per second while the learner drags. The budget below keeps that above about
two per second even on a slow CI runner (they take about 0.1 to 0.25 s on a laptop).
"""

import contextlib
import importlib
import inspect
import io
import time

import numpy as np
import pytest

pytest.importorskip("ipywidgets")
matplotlib = pytest.importorskip("matplotlib")
matplotlib.use("Agg")

import ipywidgets  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

from gnclab import viz, viz_m02, viz_m05, viz_m06  # noqa: E402

VIZ_MODULES = ["gnclab.viz"] + [f"gnclab.viz_m{k:02d}" for k in range(2, 11)]
REDRAW_BUDGET_S = 1.5


def _explorers():
    found = []
    for name in VIZ_MODULES:
        mod = importlib.import_module(name)
        for fname, fn in inspect.getmembers(mod, inspect.isfunction):
            if fn.__module__ == name and "interact(" in inspect.getsource(fn):
                found.append(pytest.param(fn, id=f"{name.split('.')[-1]}.{fname}"))
    return found


EXPLORERS = _explorers()


def _panel(monkeypatch, explorer):
    got = {}
    monkeypatch.setattr(ipywidgets, "interact", lambda fn, **kw: got.update(fn=fn, widgets=kw))
    explorer()
    plt.close("all")
    return got["fn"], got["widgets"]


def test_slider_refuses_redraw_on_release():
    with pytest.raises(ValueError):
        viz.slider("x (m)", min=0, max=1, continuous_update=False)
    assert viz.slider("x (m)", min=0, max=1).continuous_update is True


@pytest.mark.parametrize("explorer", EXPLORERS)
def test_every_slider_updates_while_dragged(monkeypatch, explorer):
    _, widgets = _panel(monkeypatch, explorer)
    sliders = {k: w for k, w in widgets.items() if hasattr(w, "continuous_update")}
    assert sliders
    for name, w in sliders.items():
        assert w.continuous_update is True, f"{name} redraws only when the slider is let go"


def _png_show():
    for num in plt.get_fignums():
        viz._render_png(plt.figure(num), {})        # as the live panel draws it
    plt.close("all")


@pytest.mark.parametrize("explorer", EXPLORERS)
def test_every_redraw_is_fast_enough_to_follow_a_drag(monkeypatch, explorer):
    """Move each slider to a value it has not had yet (no cache hit) and time the redraw,
    picture rendering included, as the live panel does it (first picture of a panel:
    the slowest case, with the layout pass)."""
    show, widgets = _panel(monkeypatch, explorer)
    monkeypatch.setattr(plt, "show", lambda *a, **k: _png_show())
    start = {k: w.value for k, w in widgets.items()}
    with contextlib.redirect_stdout(io.StringIO()):
        show(**start)                       # first picture: imports and warm-up
        for name, w in widgets.items():
            if isinstance(w, ipywidgets.Checkbox):
                value = not w.value
            else:
                lo, hi = w.min, w.max
                x = lo + 0.37 * (hi - lo)
                value = w.base ** x if isinstance(w, ipywidgets.FloatLogSlider) else x
            t0 = time.perf_counter()
            show(**{**start, name: value})
            took = time.perf_counter() - t0
            assert took < REDRAW_BUDGET_S, f"{name}: redraw took {took:.2f} s"


# ---- no flicker and no jumps while a slider moves (Burki, 2026-12-18) -------------
#
# ipywidgets' interact cleared its output and put in a new picture for every step. A new
# picture has no height until the browser has decoded it: for a frame the figure was gone
# and the page below jumped up (WebKitGTK, the Linux desktop app: 26 blank and 14 jumping
# frames in 7 s of slider moves; 0 and 0 with the live panel). Each picture was also cut to
# its own tight box, so it changed size while a slider moved.

def _sweep_values(w):
    if isinstance(w, ipywidgets.Checkbox):
        return [not w.value, w.value]
    xs = [w.min, w.max, w.min + 0.5 * (w.max - w.min)]
    return [w.base ** x for x in xs] if isinstance(w, ipywidgets.FloatLogSlider) else xs


@pytest.mark.parametrize("explorer", EXPLORERS)
def test_live_panel_swaps_the_picture_in_place_and_keeps_its_size(monkeypatch, explorer):
    from PIL import Image

    show, widgets = _panel(monkeypatch, explorer)

    def no_clear(*_a, **_k):
        raise AssertionError("the live panel must not clear its output (the page jumps)")

    monkeypatch.setattr(ipywidgets.Output, "clear_output", no_clear)
    panel = viz._LivePanel(show, widgets)
    children, images, text = panel.box.children, list(panel.images), panel.text
    assert len(images) == 1 and images[0].format == "png"
    size = Image.open(io.BytesIO(images[0].value)).size
    lines = len("".join(o["text"] for o in text.outputs).splitlines())
    seen = {images[0].value}
    for w in widgets.values():
        for value in _sweep_values(w):
            w.value = value
            assert panel.box.children == children and panel.images == images
            assert panel.text is text
            assert Image.open(io.BytesIO(images[0].value)).size == size, "the picture changed size"
            now = len("".join(o["text"] for o in text.outputs).splitlines())
            assert now >= lines, "the text got shorter: what is below it moves up"
            assert not any(o["name"] == "stderr" for o in text.outputs), text.outputs
            lines = now
            seen.add(images[0].value)
    assert len(seen) > 1, "the picture did not follow the sliders"
    plt.close("all")


def test_live_uses_an_interact_that_others_put_in(monkeypatch):
    """The phone app, the textbook build and the tests put in their own interact."""
    calls = []
    monkeypatch.setattr(ipywidgets, "interact", lambda fn, **kw: calls.append((fn, kw)))
    w = viz.slider("x (m)", min=0, max=1, value=0.5)
    viz._live(print, x=w)
    assert calls == [(print, {"x": w})]


def test_live_panel_shows_an_error_under_the_picture():
    w = viz.slider("x (m)", min=0, max=1, value=0.5)

    def show(x):
        if x > 0.7:
            raise ValueError("too far")
        plt.plot([0, x])
        plt.show()
        print("x =", x)

    panel = viz._LivePanel(show, {"x": w})
    w.value = 0.9
    assert "too far" in panel.text.outputs[-1]["text"] and panel.text.outputs[-1]["name"] == "stderr"
    w.value = 0.2
    assert [o["name"] for o in panel.text.outputs] == ["stdout"]


def test_rendered_box_only_grows_and_holds_the_whole_figure():
    """Wider tick labels grow the box once; narrower ones do not shrink it. The picture is
    the figure drawn into that box (the same pixels as savefig with that box)."""
    from matplotlib.transforms import Bbox
    from PIL import Image

    state = {}

    def picture(ymax):
        fig, ax = plt.subplots(figsize=(4, 3), dpi=100)
        ax.plot([0, 1], [0, ymax])
        ax.set(xlabel="x (m)", ylabel="y (m)")
        png, size = viz._render_png(fig, state)
        ref = io.BytesIO()
        b = state["box"]
        fig.savefig(ref, format="png", dpi=100, pad_inches=0,
                    bbox_inches=Bbox([[b[0] / 100, b[1] / 100], [b[2] / 100, b[3] / 100]]))
        plt.close(fig)
        assert np.array_equal(np.asarray(Image.open(io.BytesIO(png))), np.asarray(Image.open(ref)))
        assert Image.open(io.BytesIO(png)).size == size
        return size

    small = picture(1)
    assert picture(2) == small                       # the first box has room at the sides
    wide = picture(1e12 * 7.77)                      # much wider tick labels and offset text
    assert wide[0] >= small[0] and wide[1] >= small[1]
    assert picture(1) == wide                        # never smaller again


# ---- the faster code gives the same pictures ------------------------------------

def test_polhode_paths_stay_on_the_sphere_and_the_energy_ellipsoid():
    for I2 in (4.2, 6.0, 7.8):
        I = np.array([4.0, I2, 8.0])
        Hb, major = viz_m02._polhode_paths(I2)
        assert Hb.shape[:2] == (14, 3) and major.shape == (14,)
        assert np.allclose(np.linalg.norm(Hb, axis=1), 1.0, rtol=1e-7, atol=0)
        T2 = np.sum(Hb ** 2 / I[None, :, None], axis=1)           # 2T = sum H_i^2 / I_i
        assert np.allclose(T2, T2[:, :1], rtol=1e-7, atol=0)
        assert viz_m02._polhode_paths(I2) is viz_m02._polhode_paths(I2 + 0.0)  # cached
    assert 0 < viz_m02._polhode_paths(6.0)[1].sum() < 14     # both families drawn


def test_monte_carlo_nees_keeps_its_numbers():
    """The runs now go through the filter together; the numbers stay those of one run
    after the other (values of the loop version, 0.14.3)."""
    nees, nis = viz_m05._mc_nees(1.0, 1.0)
    assert nees.shape == nis.shape == (100, 60)
    np.testing.assert_allclose(nees.mean(axis=0)[[0, 30, 59]], [1.644488, 1.70316, 1.877816], rtol=1e-6)
    np.testing.assert_allclose(nis.mean(axis=0)[[0, 59]], [0.948624, 1.256557], rtol=1e-5)
    nees, _ = viz_m05._mc_nees(1.0, 1e-3)
    np.testing.assert_allclose(nees.mean(axis=0)[[0, 30, 59]], [2.496565, 848.794838, 1073.398252],
                               rtol=1e-6)


def test_wahba_spread_keeps_its_numbers():
    """Values of the loop version, 0.14.3 (the scipy solver, 1500 noisy pairs)."""
    np.testing.assert_allclose(viz_m06._wahba_spread(90, 0.5), [0.51310709, 0.49534616, 0.34456249],
                               rtol=1e-7)
    np.testing.assert_allclose(viz_m06._wahba_spread(30, 1.0), [2.63567925, 0.99006454, 0.69507556],
                               rtol=1e-7)
