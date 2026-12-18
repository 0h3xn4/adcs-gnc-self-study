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



def _wrap(text: str, columns: int) -> str:
    """Wrap each line of `text` to `columns`. A continued line keeps the line's indent plus
    the width of a list marker ("1. ", "• "), so that it starts under the text."""
    import re
    import textwrap
    out = []
    for line in text.splitlines():
        m = re.match(r"(\s*)((?:\d+\.|•)\s+)?", line)
        indent = " " * (len(m.group(1)) + len(m.group(2) or ""))
        out.append(textwrap.fill(line, width=max(30, columns - 1), subsequent_indent=indent,
                                 break_long_words=False, break_on_hyphens=False) if line.strip() else line)
    return "\n".join(out)

def main(argv: list[str] | None = None) -> int:
    _utf8_console()
    from gnclab.content import UnknownId
    from gnclab.paths import CourseFilesNotFound
    from gnclab.state import StateFileError
    try:
        return _main(argv)
    except (CourseFilesNotFound, StateFileError, UnknownId) as exc:
        print(f"gnclab: {exc}", file=sys.stderr)
        return 2
    except (KeyboardInterrupt, EOFError):
        print("\nStopped.", file=sys.stderr)
        return 130


def _positive_int(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a whole number") from None
    if value < 1:
        raise argparse.ArgumentTypeError(f"must be 1 or more, not {value}")
    return value


def _score(text: str) -> float:
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a number") from None
    if not 0.0 <= value <= 10.0:
        raise argparse.ArgumentTypeError(f"a score is 0 to 10, not {text}")
    return value


def _module_id(text: str) -> str:
    from gnclab import content
    try:
        return content.module(text).id
    except content.UnknownId as exc:
        raise argparse.ArgumentTypeError(str(exc)) from None


# Files that gnclab writes in the progress folder. `reset` deletes only these.
_PROGRESS_FILES = ("state.json", "state.json.bak", "state.v1.json.bak", "log.jsonl",
                   "state.lock", "state.tmp")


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
    s.add_argument("-r", "--rounds", type=_positive_int, default=1)
    s.add_argument("--seed", type=int)

    s = sub.add_parser("entry", help="entry test of a lesson: one problem per concept; a "
                                     "full pass does its drill step")
    s.add_argument("lesson")
    s.add_argument("--seed", type=int)

    sub.add_parser("why", help="why spaced, mixed and difficult practice helps")

    s = sub.add_parser("reflect", help="optional note after a lesson: what was hardest, and "
                                       "what will you do about it")
    s.add_argument("lesson")
    s.add_argument("text", nargs=argparse.REMAINDER, help="the note (else you are asked)")

    s = sub.add_parser("pretest", help="try one problem before you read a lesson (not scored)")
    s.add_argument("lesson")
    s.add_argument("--seed", type=int)

    s = sub.add_parser("goal", help="weekly study goal in minutes and the progress this week")
    s.add_argument("minutes", nargs="?", type=int, help="minutes per week; 0 removes the goal")

    s = sub.add_parser("selfcheck", help="Check yourself with typed answers, then the key "
                                         "points (practice, not graded)")
    s.add_argument("lesson")

    s = sub.add_parser("recall", help="recall first: problems on what a lesson builds on")
    s.add_argument("lesson")
    s.add_argument("--seed", type=int)

    s = sub.add_parser("worked", help="worked example with fading steps, e.g. m01.L1")
    s.add_argument("lesson", nargs="?", help="omit to list the lessons with an example")
    s.add_argument("-r", "--rounds", type=_positive_int, default=2,
                   help="fading rounds after the full example (default 2)")
    s.add_argument("--seed", type=int)
    s.add_argument("--show", action="store_true",
                   help="show the example also when your results in the lesson are strong")

    s = sub.add_parser("review", help="spaced-repetition review of due concepts")
    s.add_argument("-n", "--limit", type=_positive_int, default=15,
                   help="most concepts per session (default 15)")

    s = sub.add_parser("interview", help="timed interview questions")
    s.add_argument("modules", nargs="*", default=["m01"], type=_module_id)
    s.add_argument("-n", type=_positive_int, default=3, help="number of questions")
    s.add_argument("-t", "--seconds", type=_positive_int, default=120,
                   help="time limit per question")

    s = sub.add_parser("exam", help="module exam, offline: 10 questions, pass mark 7/10 "
                                    "opens the next module")
    s.add_argument("module", type=_module_id, help="e.g. m01")
    s.add_argument("--seed", type=int, help=argparse.SUPPRESS)

    s = sub.add_parser("exam-log", help="record an exam result (used by the optional "
                                        "Claude Code examiner skills)")
    s.add_argument("module", type=_module_id)
    s.add_argument("score", type=_score, help="0..10")
    s.add_argument("--kind", default="oral", choices=["oral", "mock-interview", "derivation", "project"])
    s.add_argument("--notes", default="")

    s = sub.add_parser("report", help="course reports: alignment (goals and their practice "
                                      "and test items), retention (delayed tests per lesson)")
    s.add_argument("kind", choices=["alignment", "retention"])
    s.add_argument("module", nargs="?", type=_module_id, help="only this module, e.g. m01")

    s = sub.add_parser("reset", help="delete all progress (for a fresh copy of the course)")
    s.add_argument("--yes", action="store_true", help="confirm; nothing is deleted without it")

    s = sub.add_parser("app", help="open the home screen (next steps, checks, drills) with JupyterLab",
                       add_help=False)
    s.add_argument("app_args", nargs=argparse.REMAINDER)

    s = sub.add_parser("lessons", help="build lesson notebooks from their Markdown sources")
    s.add_argument("--force", action="store_true",
                   help="rebuild existing notebooks (each old one is saved to "
                        "notebooks/backup/ first)")
    s.add_argument("--module", type=_module_id, help="only this module, e.g. m02")

    args = sys.argv[1:] if argv is None else list(argv)
    if args[:1] == ["app"]:
        # `gnclab app` has its own options (see gnclab.app.server.parse_args).
        from gnclab.app import launch
        return launch(args[1:])
    a = p.parse_args(args)

    if a.cmd == "next":
        from gnclab.progress import next_steps, terminal_width
        steps = next_steps()
        print("Next:\n")
        for i, step in enumerate(steps, 1):
            print(_wrap(f"{i}. {step}", terminal_width()) + "\n")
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
            try:
                expr = input("your result> ")
            except (EOFError, KeyboardInterrupt):
                print("\nStopped. Nothing recorded.")
                return 1
        return 0 if derive(a.item, expr) else 1
    elif a.cmd == "drill":
        from gnclab.drills import drill
        drill(a.target, a.rounds, a.seed)
    elif a.cmd == "entry":
        from gnclab.drills import entry
        entry(a.lesson, a.seed)
    elif a.cmd == "why":
        from gnclab.why import text
        print(text())
    elif a.cmd == "reflect":
        from gnclab.reflect import run as run_reflect
        run_reflect(a.lesson, " ".join(a.text) if a.text else None)
    elif a.cmd == "pretest":
        from gnclab.drills import pretest
        pretest(a.lesson, a.seed)
    elif a.cmd == "goal":
        from gnclab import goal
        if a.minutes is not None:
            if a.minutes < 0:
                print("gnclab: give 0 or more minutes")
                return 2
            goal.set_goal(a.minutes)
            print(f"Weekly goal: {a.minutes} min." if a.minutes else "Weekly goal removed.")
        print(goal.text())
    elif a.cmd == "selfcheck":
        from gnclab.selfcheck import run as run_selfcheck
        run_selfcheck(a.lesson)
    elif a.cmd == "recall":
        from gnclab.drills import recall
        recall(a.lesson, a.seed)
    elif a.cmd == "worked":
        from gnclab import worked
        if not a.lesson:
            print("Lessons with a worked example: " + ", ".join(worked.lessons()))
            return 0
        worked.run(a.lesson, a.rounds, a.seed, show=a.show)
    elif a.cmd == "review":
        from gnclab.drills import review
        review(a.limit)
    elif a.cmd == "interview":
        from gnclab.interview import run
        run(a.modules, a.n, a.seconds)
    elif a.cmd == "exam":
        from gnclab.exam import run as run_exam
        res = run_exam(a.module, a.seed)
        return 0 if res and res["passed"] else 1
    elif a.cmd == "exam-log":
        from gnclab import state
        state.record_exam(a.module, a.score, a.kind, a.notes)
        print("Recorded.")
    elif a.cmd == "report" and a.kind == "retention":
        from gnclab.retention import report
        print(report(a.module))
    elif a.cmd == "report":
        from gnclab.alignment import report
        print(report(a.module))
    elif a.cmd == "reset":
        from gnclab.paths import progress_dir, repo_root
        folder = progress_dir()
        files = [folder / n for n in _PROGRESS_FILES if (folder / n).is_file()]
        summary = repo_root() / "PROGRESS.md"
        if summary.is_file():
            files.append(summary)
        others = sorted(p.name for p in folder.glob("*")
                        if p.name not in _PROGRESS_FILES and p.name != ".gitkeep")
        if not a.yes:
            print(f"Progress folder: {folder}")
            print("This deletes:", ", ".join(p.name for p in files) or "(nothing)")
            if others:
                print("It keeps your other files there:", ", ".join(others))
            print("Run `gnclab reset --yes` to confirm.")
            return 1
        for p in files:
            p.unlink(missing_ok=True)
        print(f"Deleted {len(files)} progress file(s) in {folder}. Start with `gnclab next`.")
    elif a.cmd == "lessons":
        from gnclab.notebooks import build
        print("\n".join(build(a.force, a.module).lines(a.module)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
