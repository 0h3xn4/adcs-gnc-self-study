"""Timed interview questions with self-scoring against key points.

Answer out loud or in writing before you look at the key points. That is the
skill an interview tests: retrieve and explain under time pressure.
"""

from __future__ import annotations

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


def run(module_ids: list[str], n: int = 3, seconds: int = 120, seed: int | None = None) -> None:
    rng = np.random.default_rng(seed)
    for q in _pick(module_ids, n, rng):
        print(f"\n[{q.id}] ({seconds} s) {q.question}")
        start = time.monotonic()
        input("Answer out loud or on paper, then press Enter… ")
        used = time.monotonic() - start
        late = "  — over time" if used > seconds else ""
        print(f"Time: {used:.0f} s{late}\nKey points:")
        for kp in q.key_points:
            print(f"  • {kp}")
        while True:
            raw = input("Score yourself: 0 = missed most, 1 = partial, 2 = all key points> ").strip()
            if raw in {"0", "1", "2"}:
                break
        state.record_interview(q.id, int(raw), used)
    print("\nFor a full mock interview, ask Claude Code: /mock-interview m01")
