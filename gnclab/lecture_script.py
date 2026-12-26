"""Lecture scripts as text files (``lectures/mNN/LN_<slug>.script.md``).

The narration of a lecture lives in one readable file, not inside the
animation code. The same file feeds the video renderer, the recording page
(``lectures/pipeline/recorder``) and the subtitles. Format::

    # m01.L1 Title of the lecture
    ## chapter-id | Heading on screen
    [chapter-id.1 | tone | source location, or "-"]
    The text of one passage, as it is spoken.

Tones are those of ``gnclab.lecture_anim.TONES`` (normal, key, plain, question).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

TONES = ("normal", "key", "plain", "question")


@dataclass
class Block:
    id: str
    tone: str
    cite: str | None
    text: str


@dataclass
class Chapter:
    id: str
    title: str
    blocks: list[Block] = field(default_factory=list)


@dataclass
class Script:
    lecture_id: str
    title: str
    chapters: list[Chapter]

    @property
    def blocks(self) -> list[Block]:
        return [b for c in self.chapters for b in c.blocks]

    def __getitem__(self, block_id: str) -> Block:
        for b in self.blocks:
            if b.id == block_id:
                return b
        raise KeyError(block_id)

    def chapter(self, chapter_id: str) -> Chapter:
        for c in self.chapters:
            if c.id == chapter_id:
                return c
        raise KeyError(chapter_id)


def load_script(path) -> Script:
    """Parse a script file. Raises ValueError with the line number on a format error."""
    head, chapters, ids = None, [], set()
    current: Block | None = None
    for no, raw in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()

        def bad(why):
            return ValueError(f"{path}:{no}: {why}: {line[:60]!r}")
        if m := re.fullmatch(r"# (m\d\d\.L\d) (.+)", line):
            head = m.groups()
        elif line.startswith("## "):
            parts = [p.strip() for p in line[3:].split("|", 1)]
            if len(parts) != 2:
                raise bad("chapter needs 'id | heading'")
            chapters.append(Chapter(*parts))
            current = None
        elif line.startswith("["):
            m = re.fullmatch(r"\[([\w.]+) \| (\w+) \| (.+)\]", line)
            if not m or not chapters:
                raise bad("block needs '[id | tone | source]' inside a chapter")
            bid, tone, cite = m.groups()
            if tone not in TONES:
                raise bad(f"unknown tone {tone}")
            if bid in ids or not bid.startswith(chapters[-1].id + "."):
                raise bad("duplicate id, or id of another chapter")
            ids.add(bid)
            current = Block(bid, tone, None if cite == "-" else cite, "")
            chapters[-1].blocks.append(current)
        elif line:
            if current is None:
                raise bad("text outside a block")
            current.text = (current.text + " " + line).strip()
    if head is None:
        raise ValueError(f"{path}: no '# mNN.LN Title' line")
    empty = [b.id for c in chapters for b in c.blocks if not b.text]
    if empty:
        raise ValueError(f"{path}: blocks without text: {empty}")
    return Script(head[0], head[1], chapters)
