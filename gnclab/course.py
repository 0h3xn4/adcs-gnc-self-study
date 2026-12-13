"""The course folder of the desktop app: install it and update it, without git.

A git clone gets new course files with ``git pull``. The desktop app has no
git: it carries the course files of its version (the *payload*) and copies
them into the learner's course folder (default ``Documents/gnclab``).

Who owns what in the course folder:

- **The course** (``graders/``, ``lessons/``, ``docs/``, ``labs/``,
  ``hardware/``, ``sources/``, the project briefs ``projects/*.md``,
  ``.claude/``, ``CLAUDE.md``, ``README.md``, ``CHANGELOG.md``,
  ``LICENSE``, and ``.gnclab/content/``, a copy of ``gnclab/content/m*.py``
  for the examiner): an update replaces these files. If the learner changed one,
  the old file is first copied to ``backup/<date_time>/``.
- **The learner** (``workspace/``, ``notebooks/``, ``progress/``,
  ``projects/mXX/``, anything else): an update never changes or deletes
  these. It only adds workspace stubs that do not exist yet (a new module).

``.gnclab/manifest.json`` records the course version and the hash of every
course file as installed, so an update can tell a changed file from an
unchanged one.

Command line (used by the desktop app)::

    python -m gnclab.course pack <repository> <payload folder>
    python -m gnclab.course sync <payload folder> <course folder>
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib
import json
import shutil
import sys
from dataclasses import dataclass, field
from pathlib import Path

# Course-owned folders and files, relative to the repository root.
COURSE_DIRS = ("graders", "lessons", "docs", "labs", "hardware", "sources", ".claude",
               ".gnclab/content")
COURSE_FILES = ("CLAUDE.md", "README.md", "CHANGELOG.md", "LICENSE")
COURSE_GLOBS = ("projects/*.md",)
# The examiner skills (.claude/skills) read the module content files. pack()
# copies gnclab/content/m*.py to .gnclab/content/: a "gnclab" folder in the
# course folder could shadow the installed gnclab package.
CONTENT_SRC, CONTENT_DEST = "gnclab/content", ".gnclab/content"
SKIP_NAMES = {"__pycache__", ".ipynb_checkpoints", ".pytest_cache", ".DS_Store"}
SKIP_SUFFIXES = {".pyc", ".ipynb"}
# Learner-owned folders that an install creates (empty) if they are missing.
LEARNER_DIRS = ("workspace", "notebooks", "progress", "projects")

MANIFEST = Path(".gnclab") / "manifest.json"
PAYLOAD_INFO = "course.json"


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 16), b""):
            h.update(block)
    return h.hexdigest()


def _skip(rel: Path) -> bool:
    return any(part in SKIP_NAMES for part in rel.parts) or rel.suffix in SKIP_SUFFIXES


def course_files(root: Path) -> list[str]:
    """Course-owned files under ``root``, as POSIX paths relative to it."""
    root = Path(root)
    out: set[str] = set()
    for d in COURSE_DIRS:
        base = root / d
        if base.is_dir():
            for p in base.rglob("*"):
                rel = p.relative_to(root)
                if p.is_file() and not _skip(rel):
                    out.add(rel.as_posix())
    for name in COURSE_FILES:
        if (root / name).is_file():
            out.add(name)
    for pattern in COURSE_GLOBS:
        for p in root.glob(pattern):
            if p.is_file():
                out.add(p.relative_to(root).as_posix())
    return sorted(out)


def _stubs() -> Path:
    return Path(importlib.import_module("gnclab.stubs").__file__).parent


def stub_files() -> list[str]:
    """Workspace stub files, as paths relative to ``workspace/``."""
    base = _stubs()
    return sorted(p.relative_to(base).as_posix() for p in base.rglob("*")
                  if p.is_file() and not _skip(p.relative_to(base)) and p.name != "__init__.py")


# ---- pack: repository -> payload ---------------------------------------------

def pack(repo: Path, payload: Path, version: str | None = None) -> list[str]:
    """Copy the course files of ``repo`` into ``payload`` (a new or empty folder)."""
    from gnclab import __version__
    repo, payload = Path(repo), Path(payload)
    if payload.exists() and any(payload.iterdir()):
        raise FileExistsError(f"{payload} is not empty")
    pairs = [(repo / rel, rel) for rel in course_files(repo)]
    pairs += [(f, f"{CONTENT_DEST}/{f.name}") for f in sorted((repo / CONTENT_SRC).glob("m*.py"))]
    files = sorted(rel for _, rel in pairs)
    for src, rel in pairs:
        dest = payload / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
    (payload / PAYLOAD_INFO).write_text(
        json.dumps({"version": version or __version__, "files": len(files)}, indent=1) + "\n",
        encoding="utf-8")
    return files


def payload_version(payload: Path) -> str:
    return json.loads((Path(payload) / PAYLOAD_INFO).read_text(encoding="utf-8"))["version"]


# ---- sync: payload -> course folder -------------------------------------------

@dataclass
class SyncReport:
    version: str
    previous: str | None
    added: list[str] = field(default_factory=list)
    updated: list[str] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)
    backed_up: list[str] = field(default_factory=list)
    stubs_added: list[str] = field(default_factory=list)
    backup_dir: str | None = None

    @property
    def changed(self) -> bool:
        return bool(self.added or self.updated or self.removed or self.stubs_added)

    def lines(self) -> list[str]:
        if self.previous is None:
            head = f"Installed course version {self.version} ({len(self.added)} files)."
        elif self.previous != self.version or self.changed:
            head = (f"Updated the course from {self.previous} to {self.version}: "
                    f"{len(self.added)} new, {len(self.updated)} changed, "
                    f"{len(self.removed)} removed files.")
        else:
            head = f"Course version {self.version} is up to date."
        out = [head]
        if self.stubs_added:
            out.append("New workspace files: " + ", ".join(f"workspace/{s}" for s in self.stubs_added))
        if self.backed_up:
            out.append(f"You had changed {len(self.backed_up)} course file(s). The old copies are in "
                       f"{self.backup_dir}: " + ", ".join(self.backed_up))
        return out


def _read_manifest(dest: Path) -> dict:
    path = dest / MANIFEST
    if not path.is_file():
        return {"version": None, "files": {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {"version": data.get("version"), "files": dict(data.get("files", {}))}
    except (OSError, ValueError):
        return {"version": None, "files": {}}


def _write_manifest(dest: Path, version: str, files: dict[str, str]) -> None:
    path = dest / MANIFEST
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps({"version": version, "files": files}, indent=1, sort_keys=True) + "\n",
                   encoding="utf-8")
    tmp.replace(path)


def sync(payload: Path, dest: Path, now: dt.datetime | None = None) -> SyncReport:
    """Install or update the course in ``dest`` from ``payload``. See the module docstring."""
    payload, dest = Path(payload), Path(dest)
    version = payload_version(payload)
    old = _read_manifest(dest)
    report = SyncReport(version=version, previous=old["version"])
    stamp = (now or dt.datetime.now()).strftime("%Y-%m-%d_%H%M%S")
    backup = dest / "backup" / stamp

    def back_up(rel: str) -> None:
        target = backup / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(dest / rel, target)
        report.backed_up.append(rel)
        report.backup_dir = str(backup)

    new_files: dict[str, str] = {}
    for rel in course_files(payload):
        src, target = payload / rel, dest / rel
        new_hash = _sha256(src)
        new_files[rel] = new_hash
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)
            report.added.append(rel)
            continue
        have = _sha256(target)
        if have == new_hash:
            continue
        if rel in old["files"] and have != old["files"][rel]:
            back_up(rel)  # the learner changed a course file
        elif rel not in old["files"]:
            back_up(rel)  # a file of the learner's with a course file's name
        shutil.copy2(src, target)
        report.updated.append(rel)

    for rel, installed_hash in old["files"].items():
        if rel in new_files:
            continue
        target = dest / rel
        if not target.is_file():
            continue
        if _sha256(target) != installed_hash:
            back_up(rel)
        target.unlink()
        report.removed.append(rel)

    stubs = _stubs()
    for rel in stub_files():
        target = dest / "workspace" / rel
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(stubs / rel, target)
            report.stubs_added.append(rel)
    init = dest / "workspace" / "__init__.py"
    if not init.exists():
        init.write_text("", encoding="utf-8")
    for d in LEARNER_DIRS:
        (dest / d).mkdir(parents=True, exist_ok=True)

    _write_manifest(dest, version, new_files)
    return report


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m gnclab.course", description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("pack", help="copy the course files of a repository into a payload folder")
    s.add_argument("repo", type=Path)
    s.add_argument("payload", type=Path)
    s = sub.add_parser("sync", help="install or update a course folder from a payload folder")
    s.add_argument("payload", type=Path)
    s.add_argument("dest", type=Path)
    a = p.parse_args(argv)
    if a.cmd == "pack":
        files = pack(a.repo, a.payload)
        print(f"Packed {len(files)} course files into {a.payload}")
    else:
        print("\n".join(sync(a.payload, a.dest).lines()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
