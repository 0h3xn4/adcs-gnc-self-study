"""Check yourself with typed answers (DID-08, DID-09).

SPOILER WARNING: key points are answers.
"""

import json


def test_every_lesson_has_questions_and_matches_are_valid():
    from gnclab import content, selfcheck
    from gnclab.content.selfcheck import KEY_POINTS
    keys = set()
    for les in content.all_lessons():
        qs = selfcheck.questions(les.id)
        assert 2 <= len(qs) <= 4, les.id
        keys |= {q.key for q in qs}
        for q in qs:
            assert q.text and not q.text.startswith("Type your answers")
    for key, iq in KEY_POINTS.items():
        assert key in keys, key
        mod = content.module(key[:3])
        assert any(q.id == iq for q in mod.interview), (key, iq)


def test_selfcheck_shows_key_points_after_the_answer_and_logs_marks(capsys, monkeypatch, tmp_path):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import selfcheck, state
    typed = iter(["no singularity", "", "1 4 9", "q"])
    assert selfcheck.run("m01.L3", input_fn=lambda _: next(typed)) == 1
    out = capsys.readouterr().out
    assert out.index("1. Why do flight codes prefer") < out.index("Key points:")
    assert "Re-read for: 2, 3." in out and "Stopped." in out
    ev = json.loads(state._log_path().read_text().splitlines()[-1])
    assert ev == {**ev, "event": "selfcheck", "question": "m01.L3#1", "had": [1, 4], "of": 4,
                  "chars": 14}
    assert state.load()["concepts"] == {}                     # never mastery


def test_question_without_key_points_points_to_the_lesson(capsys, monkeypatch, tmp_path):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import selfcheck
    qs = selfcheck.questions("m01.L3")
    assert not qs[1].points
    typed = iter(["a", "", "", "b", "", "q"])     # q1: answer + no marks; q2: answer; stop
    assert selfcheck.run("m01.L3", input_fn=lambda _: next(typed)) == 2
    assert "Compare your answer with the Read part of m01.L3" in capsys.readouterr().out


def test_cli_selfcheck_stops_without_input(capsys, monkeypatch, tmp_path):
    monkeypatch.setenv("GNCLAB_PROGRESS_DIR", str(tmp_path))
    from gnclab import cli
    monkeypatch.setattr("builtins.input", lambda _: "q")
    cli.main(["selfcheck", "m02.L1"])
    assert "Check yourself, m02.L1" in capsys.readouterr().out
