"""``python -m gnclab.book``: build the printable textbook and its answer booklet."""

from __future__ import annotations

import argparse
from pathlib import Path

from gnclab import book


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m gnclab.book", description=__doc__)
    p.add_argument("--out", type=Path, default=Path("build/book"),
                   help="output folder (default: build/book)")
    p.add_argument("--markdown-only", action="store_true",
                   help="write the Markdown sources only (no pandoc/XeLaTeX needed)")
    p.add_argument("--no-figures", action="store_true", help="skip the explorer figures (faster)")
    p.add_argument("--module", action="append", dest="modules",
                   help="only this module, e.g. m01 (repeatable)")
    p.add_argument("--trim", choices=sorted(book.TRIMS), default=book.DEFAULT_TRIM,
                   help="page size: 7x10 (print-on-demand book, default) or a4 (home printer)")
    args = p.parse_args(argv)
    for path in book.build(args.out, pdf=not args.markdown_only, figures=not args.no_figures,
                           modules=args.modules, trim=args.trim):
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
