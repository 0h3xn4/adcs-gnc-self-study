"""Build lesson notebooks from their Markdown sources.

A lesson source is plain Markdown. Each fenced ```python block becomes a code
cell; the text between blocks becomes Markdown cells. The .md file in
``lessons/`` is the source of truth, is tracked in git and reads well on
GitHub. The .ipynb is what you work in. It is built into ``notebooks/``,
which git ignores, so ``git pull`` of a lesson correction never collides with
a notebook that you ran or edited.

Each built notebook records a hash of the source it came from
(``metadata.gnclab.source_sha256``). When a source changes, ``gnclab
lessons`` and ``gnclab next`` say that the notebook is stale.
``gnclab lessons --force`` rebuilds and first copies the old notebook to
``notebooks/backup/<time>/``, so your cells and notes are never lost.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING

from gnclab.paths import repo_root

if TYPE_CHECKING:
    import nbformat

_FENCE = re.compile(r"^```python[^\n]*\n(.*?)^```[ \t]*$", re.S | re.M)

NOTEBOOK_DIR = "notebooks"
BACKUP_DIR = "backup"   # visible: JupyterLab hides dot folders

# First cell of every notebook (AUD-12). Without it, a cell that imports your
# workspace keeps running the code it imported first, even after you edit and
# save the workspace file. ``%autoreload 2`` reloads changed modules before
# each cell runs.
AUTORELOAD = ("# Reload your workspace code when you save it (no kernel restart).\n"
              "%load_ext autoreload\n"
              "%autoreload 2")


def source_hash(text: str) -> str:
    """SHA-256 of a lesson source, independent of line endings."""
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


def md_to_notebook(text: str, source: str | None = None) -> nbformat.NotebookNode:
    """Convert a lesson source to a notebook. ``source`` is the source path
    relative to the repository root; it goes into the metadata."""
    import nbformat   # lazy: `gnclab next` only reads metadata

    nb = nbformat.v4.new_notebook()
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    nb.metadata["gnclab"] = {"source_sha256": source_hash(text)}
    if source:
        nb.metadata["gnclab"]["source"] = source
    nb.cells.append(nbformat.v4.new_code_cell(AUTORELOAD))
    pos = 0
    for match in _FENCE.finditer(text):
        md = text[pos:match.start()].strip()
        if md:
            nb.cells.append(nbformat.v4.new_markdown_cell(md))
        nb.cells.append(nbformat.v4.new_code_cell(match.group(1).rstrip()))
        pos = match.end()
    tail = text[pos:].strip()
    if tail:
        nb.cells.append(nbformat.v4.new_markdown_cell(tail))
    for i, cell in enumerate(nb.cells):   # stable ids
        cell.id = f"cell-{i:03d}"
    return nb


def lessons_dir() -> Path:
    return repo_root() / "lessons"


def notebooks_dir() -> Path:
    return repo_root() / NOTEBOOK_DIR


def sources(module: str | None = None) -> list[Path]:
    base = lessons_dir() / (module or "")
    return [p for p in sorted(base.rglob("*.md")) if p.name.lower() != "readme.md"]


def notebook_for(src: Path) -> Path:
    """notebooks/mXX/LN_name.ipynb for lessons/mXX/LN_name.md."""
    return notebooks_dir() / src.relative_to(lessons_dir()).with_suffix(".ipynb")


def notebook_state(src: Path) -> str:
    """``missing``, ``current``, ``stale`` (the source changed after the build)
    or ``unknown`` (built by gnclab 0.10 or older, which stored no hash)."""
    dst = notebook_for(src)
    if not dst.exists():
        return "missing"
    try:
        meta = json.loads(dst.read_text(encoding="utf-8")).get("metadata", {})
        stored = meta.get("gnclab", {}).get("source_sha256")
    except (ValueError, AttributeError):   # damaged or not a notebook
        return "unknown"
    if stored is None:
        return "unknown"
    return "current" if stored == source_hash(src.read_text(encoding="utf-8")) else "stale"


@dataclass
class BuildReport:
    written: list[str] = field(default_factory=list)      # new notebooks
    moved: list[str] = field(default_factory=list)        # old lessons/ notebook moved
    rebuilt: list[str] = field(default_factory=list)      # overwritten (backed up)
    stale: list[str] = field(default_factory=list)        # kept, source changed
    unknown: list[str] = field(default_factory=list)      # kept, no source hash
    backup: str | None = None                             # backup folder, if used

    def __bool__(self) -> bool:
        return bool(self.written or self.rebuilt or self.moved)

    def lines(self, module: str | None = None) -> list[str]:
        out = [f"built   {p}" for p in self.written]
        out += [f"rebuilt {p}" for p in self.rebuilt]
        out += [f"moved   {p}" for p in self.moved]
        if self.moved:
            out.append("Notebooks now live in notebooks/ (git ignores it). Your old "
                       "notebooks from lessons/ were moved there unchanged.")
        if self.backup:
            out.append(f"Your old notebooks are saved in {self.backup}/")
        mod = f" --module {module}" if module else ""
        if self.stale:
            out.append("")
            out.append("The lesson text changed after these notebooks were built:")
            out += [f"  {p}" for p in self.stale]
        if self.unknown:
            out.append("")
            out.append("These notebooks have no lesson version (built by gnclab 0.10 or "
                       "older), so gnclab cannot tell if the lesson text changed:")
            out += [f"  {p}" for p in self.unknown]
        if self.stale or self.unknown:
            out.append(f"To get the current text, run `gnclab lessons --force{mod}`. "
                       "It saves each old notebook first, so you can copy your own "
                       "cells and notes across.")
        if not out:
            out.append("Nothing to build: all notebooks are up to date.")
        return out


def _rel(p: Path) -> str:
    return p.relative_to(repo_root()).as_posix()


def _new_backup_dir() -> Path:
    """A backup folder name that no earlier run used (not created yet)."""
    base = notebooks_dir() / BACKUP_DIR / datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    path, n = base, 1
    while path.exists():
        n += 1
        path = base.with_name(f"{base.name}_{n}")
    return path


def build(force: bool = False, module: str | None = None) -> BuildReport:
    """Build notebooks/**/X.ipynb from lessons/**/X.md.

    Without ``force``, an existing notebook is never touched; a stale one is
    reported. With ``force``, every existing notebook is first copied to
    ``notebooks/backup/<local time>/`` and then rebuilt.
    """
    import nbformat

    report = BuildReport()
    backup_root = _new_backup_dir()
    for src in sources(module):
        dst = notebook_for(src)
        legacy = src.with_suffix(".ipynb")      # where gnclab 0.10 kept notebooks
        if legacy.exists() and not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(legacy), str(dst))
            report.moved.append(f"{_rel(legacy)} -> {_rel(dst)}")
        kind = notebook_state(src)
        if kind != "missing" and not force:
            if kind in ("stale", "unknown"):
                getattr(report, kind).append(_rel(dst))
            continue
        if kind != "missing":
            saved = backup_root / dst.relative_to(notebooks_dir())
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dst, saved)
            report.backup = _rel(backup_root)
        dst.parent.mkdir(parents=True, exist_ok=True)
        text = src.read_text(encoding="utf-8")
        nbformat.write(md_to_notebook(text, _rel(src)), dst)
        (report.rebuilt if kind != "missing" else report.written).append(_rel(dst))
    return report


def lesson_note(notebook: str) -> str:
    """Short note for `gnclab next` about the notebook of one lesson."""
    root = repo_root()
    dst = root / notebook
    try:
        src = lessons_dir() / dst.relative_to(notebooks_dir()).with_suffix(".md")
    except ValueError:
        return ""
    if not src.exists():
        return ""
    kind = notebook_state(src)
    module = src.parent.name
    if kind == "missing":
        return " It is not built yet: run `gnclab lessons` first."
    if kind == "stale":
        return (f" The lesson text changed after you built it: run "
                f"`gnclab lessons --force --module {module}` (it saves your old "
                "notebook first).")
    return ""
