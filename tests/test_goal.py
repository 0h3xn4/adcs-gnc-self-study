"""Weekly study goal (DID-19)."""

import datetime as dt
import json


def _log(tmp_path, *events):
    from gnclab import state
    state._log_path().parent.mkdir(parents=True, exist_ok=True)
    with state._log_path().open("a") as fh:
        for e in events:
            fh.write(json.dumps(e) + "\n")


def test_minutes_count_drills_and_exams_from_monday(monkeypatch, tmp_path):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import goal
    day = dt.date(2026, 12, 17)                       # a Thursday
    t = lambda d: f"{d.isoformat()}T10:00:00+01:00"   # noqa: E731
    _log(tmp_path,
         {"event": "drill", "time": t(dt.date(2026, 12, 13)), "seconds": 600},   # last Sunday
         {"event": "drill", "time": t(dt.date(2026, 12, 14)), "seconds": 90},
         {"event": "exam", "time": t(dt.date(2026, 12, 16)), "seconds": 1800},
         {"event": "derivation", "time": t(day), "seconds": 999},
         {"event": "drill", "time": t(day)})
    assert goal.week_start(day) == dt.date(2026, 12, 14)
    assert goal.minutes_this_week(day) == 31


def test_set_show_and_remove_the_goal(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import cli, goal, state
    assert "Set a weekly goal" in goal.text()
    assert cli.main(["goal", "90"]) == 0
    assert state.load()["goal"]["minutes_per_week"] == 90
    assert "This week: 0 of 90 min practised (drills, exams). 90 min to go." in capsys.readouterr().out
    cli.main(["goal", "0"])
    assert "goal" not in state.load()
    assert cli.main(["goal", "-5"]) == 2


def test_status_shows_the_goal_line_within_80_columns(monkeypatch, tmp_path):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import goal, progress
    goal.set_goal(150)
    text = progress.status_text(columns=80)
    line = next(ln for ln in text.splitlines() if ln.startswith("This week:"))
    assert len(line) <= 80 and "of 150 min" in line
