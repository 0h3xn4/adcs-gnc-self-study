"""One optional reflection question after a lesson (DID-21): ``gnclab reflect m01.L3``.

The note is saved in the optional field ``reflections`` of ``progress/state.json``
(``{"m01.L3": {"text": "...", "date": "2026-12-18"}}``), never graded, and shown
again when ``gnclab review`` asks a concept of that lesson.
"""

from __future__ import annotations

from gnclab import content, state

QUESTION = "What was hardest in this lesson, and what will you do about it?"


def save(lesson_id: str, text: str) -> None:
    lid = content.lesson(lesson_id).id
    with state._lock():
        st = state.load()
        notes = st.setdefault("reflections", {})
        if text.strip():
            notes[lid] = {"text": text.strip()[:2000], "date": state.today().isoformat()}
        else:
            notes.pop(lid, None)
        state.save(st)
        state.log_event("reflection", lesson=lid, chars=len(text.strip()))


def notes_for(concept_ids: list[str]) -> list[tuple[str, dict]]:
    """The saved notes of the lessons that hold these concepts, in course order."""
    notes = state.load().get("reflections", {})
    out = []
    for les in content.all_lessons():
        if les.id in notes and any(c in les.concepts for c in concept_ids):
            out.append((les.id, notes[les.id]))
    return out


def run(lesson_id: str, text: str | None = None, input_fn=None) -> bool:
    lid = content.lesson(lesson_id).id
    old = state.load().get("reflections", {}).get(lid)
    if text is None:
        if old:
            print(f"Your note of {old['date']}: {old['text']}")
        print(f"{QUESTION} (optional, never graded; Enter alone keeps the note as it is)")
        try:
            text = (input_fn or input)("> ")
        except (EOFError, KeyboardInterrupt, NotImplementedError):
            print("\nNothing saved.")
            return False
        if not text.strip():
            print("Nothing changed.")
            return False
    save(lid, text)
    print("Saved. It comes back at your next review of this lesson." if text.strip()
          else "Note removed.")
    return True
