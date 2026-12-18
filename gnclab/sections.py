"""Where a concept is taught: the lesson and its Read subsection (DID-04, DID-13).

The lesson pages put a quick check (``try_it("m01.elementary")``) at the end of
the Read subsection that teaches each concept. This module reads that map from
the pages, so a wrong drill answer can name the part to re-read.
"""

from __future__ import annotations

import re
from functools import lru_cache

from gnclab import content

_TRY = re.compile(r"""try_it\(([^)]*)\)""")
_ID = re.compile(r"""["']([^"']+)["']""")


def _page_sections(text: str) -> dict[str, str]:
    """concept id -> heading of the ``###`` subsection that holds its quick check."""
    found: dict[str, str] = {}
    heading = ""
    for line in text.splitlines():
        if line.startswith("## "):
            heading = ""
        elif line.startswith("### "):
            heading = line[4:].strip()
        for args in _TRY.findall(line):
            for cid in _ID.findall(args):
                found.setdefault(cid, heading)
    return found


@lru_cache(maxsize=1)
def concept_sections() -> dict[str, tuple[str, str]]:
    """concept id -> (lesson id, subsection heading). Empty if the pages are missing."""
    from gnclab.paths import CourseFilesNotFound, repo_root
    try:
        root = repo_root()
    except CourseFilesNotFound:
        return {}
    out: dict[str, tuple[str, str]] = {}
    for mod in content.MODULES.values():
        for lesson in mod.lessons:
            page = root / lesson.source
            if not page.is_file():
                continue
            for cid, heading in _page_sections(page.read_text(encoding="utf-8")).items():
                out.setdefault(cid, (lesson.id, heading))
    return out


def reread(concept_id: str) -> str:
    """'m01.L1, "Elementary rotations"', or the lesson id alone if the page is missing."""
    lesson_id, heading = concept_sections().get(concept_id, ("", ""))
    if not lesson_id:
        lesson_id = next((les.id for mod in content.MODULES.values() for les in mod.lessons
                          if concept_id in les.concepts), "")
    return f'{lesson_id}, "{heading}"' if heading else lesson_id
