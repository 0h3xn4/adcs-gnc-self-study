"""Retention report at the delayed test (DID-23)."""

import json


def _ev(day, concept, correct, **extra):
    return {"event": "drill", "time": f"2026-03-{day:02d}T10:00:00+01:00", "concept": concept,
            "correct": correct, **extra}


def test_delayed_tests_are_first_answers_a_day_later():
    from gnclab import retention
    evs = [_ev(1, "m01.elementary", True), _ev(1, "m01.elementary", True),     # same day: no
           _ev(2, "m01.elementary", False), _ev(2, "m01.elementary", True),    # first only
           _ev(5, "m01.elementary", True, kind=1), _ev(5, "m01.quat-def", True)]
    got = retention.delayed_tests(evs)
    assert [(e["time"][8:10], e["correct"]) for e in got] == [("02", False), ("05", True)]


def test_report_lists_rates_and_weakest(monkeypatch, tmp_path):
    from gnclab import retention
    evs = []
    for d in range(1, 6):
        evs.append(_ev(d, "m01.elementary", d % 2 == 0, kind=0))    # 2 of 4 delayed pass
        evs.append(_ev(d, "m01.quat-def", True, kind=0))           # 4 of 4
    rows = retention.tally("m01", evs)
    assert (rows["m01.L1"].tests, rows["m01.L1"].passed) == (4, 2)
    assert (rows["m01.L3"].tests, rows["m01.L3"].passed) == (4, 4)
    assert rows["m01.L2"].tests == 0 and "m02.L1" not in rows
    text = retention.report("m01", evs)
    assert "Weakest lessons (re-read them, then review): m01.L1 (50 %)\n" in text
    assert "m01.elementary #0 (50 %)" in text and "quat-def #0" not in text


def test_report_reads_the_log_and_skips_exam_lines(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import cli, state
    lines = [_ev(1, "m01.elementary", True), _ev(2, "m01.elementary", True),
             _ev(3, "m01.elementary", False, source="exam"), {"event": "exam"}]
    state._log_path().parent.mkdir(parents=True, exist_ok=True)
    state._log_path().write_text("\n".join(json.dumps(x) for x in lines) + "\nnot json\n")
    assert cli.main(["report", "retention", "m01"]) == 0
    out = capsys.readouterr().out
    assert "m01.L1       1      1 100 %" in out


def test_empty_log_explains_when_tests_start(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import cli
    cli.main(["report", "retention"])
    assert "No delayed tests yet" in capsys.readouterr().out


def test_drill_log_has_the_answer_time_kind_and_source(monkeypatch, tmp_path):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import drills, state
    drills.run_concepts(["m01.elementary"], seed=1, input_fn=lambda _: "0.5")
    ev = json.loads(state._log_path().read_text().splitlines()[-1])
    assert ev["given"] == "0.5" and ev["source"] == "drill" and isinstance(ev["kind"], int)
    assert "seconds" in ev and ev["box_before"] == 0 and ev["was_due"] is True
