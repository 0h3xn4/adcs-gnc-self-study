"""Check yourself with typed answers (DID-08, DID-09): ``gnclab selfcheck m01.L3``.

Each "Check yourself" question of a lesson: you type a short answer, then you
see the key points (where the interview bank has them) or a pointer to the
lesson, and you mark which points you had. This is practice: the marks go to
the log only, never into mastery (they are a self-rating).
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from gnclab import content, state

_SECTION = re.compile(r"## Check yourself[^\n]*\n(.*?)(?=\n## |\Z)", re.S)
_ITEM = re.compile(r"^\d+\.\s+(.*?)(?=^\d+\.|\n\n(?=\S)|\Z)", re.S | re.M)


@dataclass
class Question:
    key: str                      # "m01.L3#1"
    text: str
    points: list[str]             # empty: no key points, compare with the lesson


def questions(lesson_id: str) -> list[Question]:
    from gnclab.content.selfcheck import KEY_POINTS
    from gnclab.paths import repo_root
    lesson = content.lesson(lesson_id)
    page = (repo_root() / lesson.source).read_text(encoding="utf-8")
    m = _SECTION.search(page)
    if not m:
        return []
    bank = {q.id: q for mod in content.MODULES.values() for q in mod.interview}
    out = []
    for n, raw in enumerate(_ITEM.findall(m.group(1)), 1):
        key = f"{lesson.id}#{n}"
        iq = bank.get(KEY_POINTS.get(key, ""))
        out.append(Question(key, " ".join(raw.split()), list(iq.key_points) if iq else []))
    return out


class Stop(Exception):
    pass


def _read_answer(input_fn) -> str:
    lines = []
    while True:
        try:
            line = input_fn("> ")
        except (EOFError, KeyboardInterrupt, NotImplementedError):
            raise Stop from None
        if line.strip().lower() in {"q", "quit"} and not lines:
            raise Stop
        if not line.strip():
            return "\n".join(lines)
        lines.append(line)


def run(lesson_id: str, input_fn=None) -> int:
    """Ask each Check yourself question. Returns the number of questions answered."""
    input_fn = input_fn or input
    lesson = content.lesson(lesson_id)
    qs = questions(lesson.id)
    if not qs:
        print(f"{lesson.id} has no Check yourself questions.")
        return 0
    print(f"Check yourself, {lesson.id}: {len(qs)} questions. Type a short answer from memory "
          "(an empty line ends it), then compare. q stops. This is practice: it does not change "
          "your progress.")
    done = 0
    try:
        for k, q in enumerate(qs, 1):
            print(f"\n{k}. {q.text}")
            answer = _read_answer(input_fn)
            if q.points:
                print("Key points:")
                for i, p in enumerate(q.points, 1):
                    print(f"  {i}. {p}")
                try:
                    had = input_fn("Which points did you have? (numbers, e.g. 1 3; Enter: none) ")
                except (EOFError, KeyboardInterrupt, NotImplementedError):
                    raise Stop from None
                marks = sorted({int(t) for t in re.findall(r"\d+", had)
                                if 1 <= int(t) <= len(q.points)})
                missed = [i for i in range(1, len(q.points) + 1) if i not in marks]
                print(f"  Re-read for: {', '.join(map(str, missed))}." if missed
                      else "  All points. Next: the next question.")
            else:
                marks = []
                print(f"  No key points for this question. Compare your answer with the Read "
                      f"part of {lesson.id}.")
            state.log_event("selfcheck", question=q.key, chars=len(answer),
                            had=marks, of=len(q.points))
            done += 1
    except Stop:
        print("\nStopped.")
    return done
