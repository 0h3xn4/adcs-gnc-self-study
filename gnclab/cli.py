"""Command line: `gnclab <command>`. Start with `gnclab next`."""

from __future__ import annotations

import argparse
import sys

from gnclab import __version__


def _utf8_console() -> None:
    """Write UTF-8 so that ✓ ✗ ⬜ █ θ do not crash a cp1252 console.

    A stream that cannot show a character prints a replacement instead of
    stopping the command (and losing the result it was about to record).
    """
    for stream in (sys.stdout, sys.stderr):
        enc = (getattr(stream, "encoding", None) or "").lower().replace("-", "").replace("_", "")
        if enc != "utf8" and hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):   # stream already in use or not text
                pass


def main(argv: list[str] | None = None) -> int:
    _utf8_console()
    from gnclab.paths import CourseFilesNotFound
    from gnclab.state import StateFileError
    try:
        return _main(argv)
    except (CourseFilesNotFound, StateFileError) as exc:
        print(f"gnclab: {exc}", file=sys.stderr)
        return 2


def _main(argv: list[str] | None) -> int:
    p = argparse.ArgumentParser(prog="gnclab", description=__doc__)
    p.add_argument("--version", action="version", version=f"gnclab {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("next", help="what to do now (start here)")

    s = sub.add_parser("status", help="progress per lesson and retention")
    s.add_argument("--write", action="store_true", help="also regenerate PROGRESS.md")

    s = sub.add_parser("check", help="run the auto-grader of a lesson, e.g. m01.L1")
    s.add_argument("lesson")

    s = sub.add_parser("derive", help="check a hand derivation, e.g. m01.D1")
    s.add_argument("item", nargs="?", help="omit to list all derivations")
    s.add_argument("expr", nargs=argparse.REMAINDER,
                   help="your final expression (else you are prompted); may start with '-'")

    s = sub.add_parser("drill", help="random numeric drills for a lesson or module")
    s.add_argument("target", help="m01.L1, m01, or a concept id such as m01.quat-error")
    s.add_argument("-r", "--rounds", type=int, default=1)
    s.add_argument("--seed", type=int)

    s = sub.add_parser("review", help="spaced-repetition review of due concepts")
    s.add_argument("-n", "--limit", type=int, default=15)

    s = sub.add_parser("interview", help="timed interview questions")
    s.add_argument("modules", nargs="*", default=["m01"])
    s.add_argument("-n", type=int, default=3)
    s.add_argument("-t", "--seconds", type=int, default=120)

    s = sub.add_parser("exam-log", help="record an exam result (used by the Claude examiner)")
    s.add_argument("module")
    s.add_argument("score", type=float, help="0..10")
    s.add_argument("--kind", default="oral", choices=["oral", "mock-interview", "derivation", "project"])
    s.add_argument("--notes", default="")

    s = sub.add_parser("reset", help="delete all progress (for a fresh copy of the course)")
    s.add_argument("--yes", action="store_true", help="confirm; nothing is deleted without it")

    s = sub.add_parser("lessons", help="build lesson notebooks from their Markdown sources")
    s.add_argument("--force", action="store_true",
                   help="rebuild existing notebooks (each old one is saved to "
                        "notebooks/backup/ first)")
    s.add_argument("--module", help="only this module, e.g. m02")

    a = p.parse_args(argv)

    if a.cmd == "next":
        from gnclab.progress import next_steps
        steps = next_steps()
        print("Next:\n")
        for i, step in enumerate(steps, 1):
            print(f"{i}. {step}\n")
    elif a.cmd == "status":
        from gnclab.progress import status_text, write_progress_md
        print(f"gnclab {__version__}\n")
        print(status_text())
        if a.write:
            print(f"\nWrote {write_progress_md()}")
    elif a.cmd == "check":
        from gnclab.grading import check
        return 0 if check(a.lesson) else 1
    elif a.cmd == "derive":
        from gnclab import content
        from gnclab.derive import derive
        if not a.item:
            for mod in content.MODULES.values():
                for d in mod.derivations.values():
                    print(f"{d.id} ({d.lesson}): {d.prompt}")
            return 0
        expr = " ".join(a.expr) if a.expr else None
        if expr is None:
            derive(a.item)
            expr = input("your result> ")
        return 0 if derive(a.item, expr) else 1
    elif a.cmd == "drill":
        from gnclab.drills import drill
        drill(a.target, a.rounds, a.seed)
    elif a.cmd == "review":
        from gnclab.drills import review
        review(a.limit)
    elif a.cmd == "interview":
        from gnclab.interview import run
        run(a.modules, a.n, a.seconds)
    elif a.cmd == "exam-log":
        from gnclab import state
        state.record_exam(a.module, a.score, a.kind, a.notes)
        print("Recorded.")
    elif a.cmd == "reset":
        from gnclab.paths import progress_dir, repo_root
        files = [p for p in progress_dir().glob("*") if p.name != ".gitkeep"]
        if not a.yes:
            print("This deletes:", ", ".join(p.name for p in files) or "(nothing)")
            print("Run `gnclab reset --yes` to confirm.")
            return 1
        for p in files:
            p.unlink()
        (repo_root() / "PROGRESS.md").unlink(missing_ok=True)
        print(f"Deleted {len(files)} progress file(s). Start with `gnclab next`.")
    elif a.cmd == "lessons":
        from gnclab.notebooks import build
        print("\n".join(build(a.force, a.module).lines(a.module)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
