"""Build lesson notebooks from their Markdown sources.

A lesson source is plain Markdown. Each fenced ```python block becomes a code
cell; the text between blocks becomes Markdown cells. The .md file is the
source of truth and reads well on GitHub; the .ipynb is what you work in.
"""

from __future__ import annotations

import re
from pathlib import Path

import nbformat

from gnclab.paths import repo_root

_FENCE = re.compile(r"^```python[^\n]*\n(.*?)^```[ \t]*$", re.S | re.M)


def md_to_notebook(text: str) -> nbformat.NotebookNode:
    nb = nbformat.v4.new_notebook()
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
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
    for i, cell in enumerate(nb.cells):   # stable ids: rebuilding gives no git diff
        cell.id = f"cell-{i:03d}"
    return nb


def build(force: bool = False, module: str | None = None) -> list[str]:
    """Write lessons/**/X.ipynb next to each X.md. Keeps your edited notebooks
    unless ``force`` is set."""
    written = []
    base = repo_root() / "lessons" / (module or "")
    for src in sorted(base.rglob("*.md")):
        if src.name.lower() == "readme.md":
            continue
        dst = src.with_suffix(".ipynb")
        if dst.exists() and not force:
            continue
        nbformat.write(md_to_notebook(src.read_text(encoding="utf-8")), dst)
        written.append(str(dst.relative_to(repo_root())))
    return written
