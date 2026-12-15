"""Timed interview questions with self-scoring against key points.

Answer out loud or in writing before you look at the key points. That is the
skill an interview tests: retrieve and explain under time pressure.
Type ``q`` (or press Ctrl-C) to stop; scores given so far are saved.
"""

from __future__ import annotations

import threading
import time

import numpy as np

from gnclab import content, state


def _pick(module_ids: list[str], n: int, rng) -> list:
    pool = [q for mid in module_ids for q in content.module(mid).interview]
    st = state.load()["interview"]

    def weight(q):  # unseen and low-scoring questions first
        scores = st.get(q.id, {}).get("scores", [])
        return 3.0 if not scores else 2.5 - min(scores[-1], 2)

    w = np.array([weight(q) for q in pool], dtype=float)
    idx = rng.choice(len(pool), size=min(n, len(pool)), replace=False, p=w / w.sum())
    return [pool[i] for i in idx]


class _Stop(Exception):
    pass


def _read(prompt: str) -> str:
    try:
        text = input(prompt)
    except (EOFError, KeyboardInterrupt):
        raise _Stop from None
    if text.strip().lower() in {"q", "quit", "exit"}:
        raise _Stop
    return text


def _time_up_notice(seconds: int) -> threading.Timer:
    """Print one line when the time limit passes while the learner answers."""
    timer = threading.Timer(seconds, lambda: print(
        f"\n  ⏰ {seconds} s are up. Finish your sentence, then press Enter.", flush=True))
    timer.daemon = True
    timer.start()
    return timer


def run(module_ids: list[str], n: int = 3, seconds: int = 120, seed: int | None = None) -> None:
    module_ids = [content.module(mid).id for mid in module_ids]
    rng = np.random.default_rng(seed)
    done = 0
    try:
        for q in _pick(module_ids, n, rng):
            print(f"\n[{q.id}] (time limit {seconds} s) {q.question}")
            start = time.monotonic()
            timer = _time_up_notice(seconds)
            try:
                _read("Answer out loud or on paper, then press Enter (q stops)… ")
            finally:
                timer.cancel()
            used = time.monotonic() - start
            late = f"  — {used - seconds:.0f} s over time" if used > seconds else ""
            print(f"Time: {used:.0f} s of {seconds} s{late}\nKey points:")
            for kp in q.key_points:
                print(f"  • {kp}")
            while True:
                raw = _read("Score yourself: 0 = missed most, 1 = partial, 2 = all key points> ").strip()
                if raw in {"0", "1", "2"}:
                    break
                print("  (type 0, 1 or 2; q stops)")
            state.record_interview(q.id, int(raw), used)
            done += 1
    except _Stop:
        print(f"\nStopped. {done} score(s) saved.")
    print(f"\nOptional, if you have Claude Code: a full mock interview with "
          f"/mock-interview {' '.join(module_ids)}")
