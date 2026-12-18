"""Retention at the delayed test (DID-23): ``gnclab report retention [mXX]``.

A *delayed test* is the first answer to a concept on a day after the day of
its previous answer (a review a day or more later). This report gives, per
lesson, how many delayed tests there were and how many passed, and it lists
the weakest lessons and items (concept and problem kind). It reads
``progress/log.jsonl``; older log lines without a problem kind still count
for the lesson and the concept.

Exam answers are left out: the exam logs only missed drill questions.
"""

from __future__ import annotations

import datetime as dt
import json
from dataclasses import dataclass, field

from gnclab import content, state

MIN_TESTS = 3          # fewer delayed tests than this: not listed as weakest


@dataclass
class Tally:
    tests: int = 0
    passed: int = 0
    items: dict[str, list[int]] = field(default_factory=dict)

    @property
    def rate(self) -> float:
        return self.passed / self.tests if self.tests else 0.0


def _events() -> list[dict]:
    path = state._log_path()
    if not path.is_file():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(ev, dict) and ev.get("event") == "drill" and ev.get("source") != "exam":
            out.append(ev)
    return out


def delayed_tests(events: list[dict]) -> list[dict]:
    """The delayed tests among drill events (in log order)."""
    last: dict[str, dt.date] = {}
    seen_today: set[tuple[str, dt.date]] = set()
    out = []
    for ev in events:
        cid, when = ev.get("concept"), ev.get("time", "")
        try:
            day = dt.datetime.fromisoformat(when).date()
        except (TypeError, ValueError):
            continue
        if not cid:
            continue
        prev = last.get(cid)
        if prev is not None and prev < day and (cid, day) not in seen_today:
            out.append(ev)
        seen_today.add((cid, day))
        last[cid] = day
    return out


def tally(module: str | None = None, events: list[dict] | None = None) -> dict[str, Tally]:
    """lesson id -> Tally, in course order (lessons without delayed tests included)."""
    lesson_of = {c: les.id for les in content.all_lessons() for c in les.concepts}
    rows = {les.id: Tally() for les in content.all_lessons()
            if module is None or les.id.startswith(module + ".")}
    for ev in delayed_tests(_events() if events is None else events):
        lid = lesson_of.get(ev["concept"])
        if lid not in rows:
            continue
        t = rows[lid]
        ok = bool(ev.get("correct"))
        t.tests += 1
        t.passed += ok
        item = ev["concept"] + (f" #{ev['kind']}" if "kind" in ev else "")
        n = t.items.setdefault(item, [0, 0])
        n[0] += 1
        n[1] += ok
    return rows


def report(module: str | None = None, events: list[dict] | None = None) -> str:
    rows = tally(module, events)
    lines = ["Retention at the delayed test (first answer to a concept a day or more after "
             "the previous one)", ""]
    lines.append(f"{'Lesson':<8} {'Tests':>5} {'Passed':>6} {'Rate':>5}")
    for lid, t in rows.items():
        rate = f"{100 * t.rate:.0f} %" if t.tests else "–"
        lines.append(f"{lid:<8} {t.tests:>5} {t.passed:>6} {rate:>5}")
    total = sum(t.tests for t in rows.values())
    if not total:
        lines += ["", "No delayed tests yet. They start when you review a concept a day or more "
                      "after you drilled it (`gnclab review`)."]
        return "\n".join(lines)
    weak = sorted(((t.rate, lid) for lid, t in rows.items()
                   if t.tests >= MIN_TESTS and t.passed < t.tests))
    if weak:
        lines += ["", "Weakest lessons (re-read them, then review): "
                  + ", ".join(f"{lid} ({100 * r:.0f} %)" for r, lid in weak[:3])]
    items = sorted((p / n, item) for t in rows.values() for item, (n, p) in t.items.items()
                   if n >= MIN_TESTS and p < n)
    if items:
        lines.append("Weakest items (concept #problem kind): "
                     + ", ".join(f"{i} ({100 * r:.0f} %)" for r, i in items[:5]))
    lines += ["", f"Lessons and items need {MIN_TESTS} delayed tests or more to be listed as weak."]
    return "\n".join(lines)
