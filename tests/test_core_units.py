"""Unit tests for core paths that only the e2e run used to reach (AUD-31):
the grader result plugin, the interview picker, and every explorer panel."""

from __future__ import annotations

import importlib
import inspect
import json
import re

import numpy as np
import pytest

from gnclab import interview, pytest_plugin, state


# --- gnclab.pytest_plugin: what the grader run writes for gnclab check ---------

@pytest.fixture
def plugin_run(pytester, monkeypatch):
    """Run a grader file in-process with the plugin; return (results, state)."""
    monkeypatch.setattr(pytest_plugin, "_results", [])
    monkeypatch.setattr(pytest_plugin, "_collected", [])
    monkeypatch.setattr(pytest_plugin, "_titles", {})
    out = pytester.path / "results.json"
    monkeypatch.setenv("GNCLAB_RESULTS", str(out))

    def run(source: str):
        pytester.makepyfile(test_grader=source)
        pytester.runpytest("-p", "gnclab.pytest_plugin", "-p", "no:cacheprovider", "-q")
        state_file = out.with_name(out.name + ".state")
        return json.loads(out.read_text(encoding="utf-8")), json.loads(state_file.read_text(encoding="utf-8"))

    return run


def test_plugin_writes_one_result_per_check(plugin_run):
    results, st = plugin_run('''
        import pytest

        def test_a():
            """Frame A is orthonormal.

            More text that is not part of the title.
            """

        def test_b():
            """Trace matches the angle."""
            assert 1 + 1 == 3, "trace is 1.0, expected 2.0"

        @pytest.mark.parametrize("case", ["leo", "geo"])
        def test_c(case):
            """Period for one orbit."""
    ''')
    assert [r["title"] for r in results] == [
        "Frame A is orthonormal.", "Trace matches the angle.",
        "Period for one orbit. [leo]", "Period for one orbit. [geo]"]
    assert [r["ok"] for r in results] == [True, False, True, True]
    assert results[1]["message"] == "trace is 1.0, expected 2.0"
    assert st["finished"] is True and st["running"] is None
    assert len(st["collected"]) == 4


def test_plugin_reports_a_setup_error_as_a_failed_check(plugin_run):
    results, _ = plugin_run('''
        import pytest

        @pytest.fixture
        def broken():
            raise RuntimeError("fixture exploded")

        def test_x(broken):
            """Uses a fixture."""
    ''')
    assert len(results) == 1
    assert results[0]["ok"] is False
    assert "fixture exploded" in results[0]["message"]


def test_plugin_reports_a_file_that_cannot_load(plugin_run):
    results, st = plugin_run("import module_that_does_not_exist\n")
    assert len(results) == 1
    r = results[0]
    assert r["ok"] is False and r.get("collect_error") is True
    assert "test_grader.py could not be loaded" in r["title"]
    assert "module_that_does_not_exist" in r["message"]
    assert st["finished"] is True


def test_plugin_writes_nothing_without_results_path(pytester, monkeypatch):
    monkeypatch.delenv("GNCLAB_RESULTS", raising=False)
    monkeypatch.setattr(pytest_plugin, "_results", [])
    pytester.makepyfile(test_grader="def test_a():\n    pass\n")
    res = pytester.runpytest("-p", "gnclab.pytest_plugin", "-p", "no:cacheprovider", "-q")
    res.assert_outcomes(passed=1)
    assert not [p.name for p in pytester.path.iterdir() if p.suffix in (".json", ".state", ".tmp")]


# --- gnclab.interview ---------------------------------------------------------

def _pool(module_id="m01"):
    from gnclab import content
    return content.module(module_id).interview


def test_pick_returns_distinct_questions_and_caps_at_pool_size():
    pool = _pool()
    rng = np.random.default_rng(0)
    picked = interview._pick(["m01"], len(pool) + 5, rng)
    assert len(picked) == len(pool)
    assert len({q.id for q in picked}) == len(pool)


def test_pick_prefers_unseen_and_weak_questions():
    pool = _pool()
    strong, weak = pool[0], pool[1]
    for q in pool:
        if q is not weak:
            state.record_interview(q.id, 2, 30.0)
    state.record_interview(weak.id, 0, 30.0)
    counts = {strong.id: 0, weak.id: 0}
    rng = np.random.default_rng(1)
    for _ in range(400):
        q = interview._pick(["m01"], 1, rng)[0]
        if q.id in counts:
            counts[q.id] += 1
    # weight 2.5 for a 0 score, 0.5 for a 2 score
    assert counts[weak.id] > 2.5 * counts[strong.id]


def test_run_asks_again_until_score_is_valid_and_records_it(monkeypatch, capsys):
    answers = iter(["", "5", "x", "1"])
    monkeypatch.setattr("builtins.input", lambda *_: next(answers))
    interview.run(["m01"], n=1, seconds=120, seed=3)
    out = capsys.readouterr().out
    assert "Key points:" in out
    st = state.load()["interview"]
    assert len(st) == 1
    assert next(iter(st.values()))["scores"] == [1]


# --- explorer panels: every one runs, also at the slider limits ---------------

ipywidgets = pytest.importorskip("ipywidgets")
matplotlib = pytest.importorskip("matplotlib")
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

VIZ_MODULES = ["gnclab.viz"] + [f"gnclab.viz_m{k:02d}" for k in range(2, 11)]

# Panels that need arguments: the arguments that their lesson cell passes.
NEEDS_ARGS = {
    "gnclab.viz_m07.loop_plots": dict(num=[4.0], den=[1.0, 3.0, 2.0, 0.0], title="4/(s(s+1)(s+2))"),
}
# Helpers (not panels) and panels whose input is learner data.
NOT_PANELS = {"gnclab.viz.draw_frames", "gnclab.viz.slider", "gnclab.viz.tidy_3d",
              "gnclab.viz_m04.atmosphere_plot", "gnclab.viz_m04.osculating_elements",
              "gnclab.viz_m06.plot_errors_with_bounds", "gnclab.viz_m06.plot_nees"}


def _panels():
    found = []
    for name in VIZ_MODULES:
        mod = importlib.import_module(name)
        for fname, fn in inspect.getmembers(mod, inspect.isfunction):
            full = f"{name}.{fname}"
            if fn.__module__ != name or fname.startswith("_") or full in NOT_PANELS:
                continue
            found.append(pytest.param(fn, NEEDS_ARGS.get(full, {}), id=full.removeprefix("gnclab.")))
    return found


PANELS = _panels()


def _show(monkeypatch, capsys, fn, kwargs, pick=lambda w: w.value):
    """Run a panel. Sliders take pick(widget). Return the text the learner sees."""
    texts = []

    def fake_interact(f, **widgets):
        f(**{k: pick(w) for k, w in widgets.items()})

    monkeypatch.setattr(ipywidgets, "interact", fake_interact)
    monkeypatch.setattr(plt, "show", lambda *a, **k: texts.extend(
        t.get_text() for fig in map(plt.figure, plt.get_fignums()) for ax in fig.axes
        for t in [*ax.texts, ax.title, ax.xaxis.label, ax.yaxis.label,
                  *(ax.get_legend().texts if ax.get_legend() else [])]))
    try:
        fn(**kwargs)
    finally:
        plt.close("all")
    texts.append(capsys.readouterr().out)
    return "\n".join(texts)


def test_every_panel_is_found():
    assert len(PANELS) >= 35
    assert not set(NEEDS_ARGS) - {f"gnclab.{p.id}" for p in PANELS}


@pytest.mark.parametrize("fn, kwargs", PANELS)
def test_panel_runs_with_defaults(monkeypatch, capsys, fn, kwargs):
    assert _show(monkeypatch, capsys, fn, kwargs).strip()


@pytest.mark.parametrize("fn, kwargs", [p for p in PANELS if "interact(" in inspect.getsource(p.values[0])])
@pytest.mark.parametrize("end", ["min", "max"])
def test_panel_runs_at_slider_limits(monkeypatch, capsys, fn, kwargs, end):
    _show(monkeypatch, capsys, fn, kwargs, pick=lambda w: getattr(w, end, w.value))


# --- explorers do not answer their lesson's "See it" question -----------------

SEE_IT = [
    # (module, panel, words that would answer the question in lessons/mXX)
    ("gnclab.viz_m02", "inertia_explorer", ["cross", "swap", "degenerate", "jump"]),       # m02 L1
    ("gnclab.viz_m02", "polhode_explorer", ["separatrix"]),                                # m02 L2
    ("gnclab.viz_m03", "elements_explorer", ["plane", "in-plane", "only the satellite"]),  # m03 L2
    ("gnclab.viz_m03", "eci_vs_ecef", ["west", "shift", "per orbit", "per rev"]),          # m03 L4
    ("gnclab.viz_m04", "ground_track_iss", ["west", "shift", "per orbit", "revolutions"]), # m04 L4
    ("gnclab.viz_m10", "pass_count_spread", ["spread", "±", "+/-"]),                       # m10 L4
    ("gnclab.viz_m03", "conic_explorer", ["v_esc", "1.414", "sqrt"]),                       # m03 L1
    ("gnclab.viz_m05", "sampling_explorer", ["%", "inside", "fraction"]),                   # m05 L1
    ("gnclab.viz_m08", "cw_explorer", ["n x0", "n*x0", "n * x0", "2n", "2 n"]),             # m08 L5, D8
]


@pytest.mark.parametrize("module, panel, give_aways", SEE_IT, ids=[f"{m[1]}" for m in SEE_IT])
@pytest.mark.parametrize("end", ["default", "min", "max"])
def test_explorer_does_not_answer_see_it(monkeypatch, capsys, module, panel, give_aways, end):
    fn = getattr(importlib.import_module(module), panel)
    # A tick box has no min or max: it stays at its default (off).
    pick = (lambda w: w.value) if end == "default" else (lambda w: getattr(w, end, w.value))
    text = _show(monkeypatch, capsys, fn, {}, pick=pick).lower()
    for word in give_aways:
        assert not re.search(re.escape(word.lower()), text), f"{panel} shows {word!r}"


def test_sampling_explorer_shows_the_count_only_when_asked(monkeypatch, capsys):
    """The 2-sigma count is a check after the learner predicts: off by default, on when ticked."""
    from gnclab.viz_m05 import sampling_explorer

    tick = lambda w: True if isinstance(w.value, bool) else w.value  # noqa: E731
    text = _show(monkeypatch, capsys, sampling_explorer, {}, pick=tick)
    assert re.search(r"\d+\.\d% of samples inside the 2-sigma ellipse", text)
