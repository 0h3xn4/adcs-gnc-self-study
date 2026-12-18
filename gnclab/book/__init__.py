"""Printable course textbook (maintainers).

Builds two PDFs from the course sources, so the book never drifts from the
course:

* ``ADCS-GNC-Textbook.pdf``: one chapter per module. Each lesson becomes a
  section (its text, the explorer figures, the programming exercise with the
  function contracts, the derivations and the review questions). Each chapter
  ends with numbered exercises and a chapter project (homework). No answers.
* ``ADCS-GNC-Textbook-Answers.pdf``: the answers to the numbered numeric
  exercises, with the same "why" line that ``gnclab drill`` prints after an
  attempt. Nothing else: derivation targets, grader checks, interview key
  points and reference code are never printed (the course checks those with
  ``gnclab derive``, ``gnclab check`` and ``gnclab exam``).

The exercises are drill problems with fixed seeds (one per generator), so
every build prints the same numbers and the answer booklet matches the book.

Both PDFs are print-ready for a bound book (print on demand): DIN A4 pages
(``--trim 17x24`` for the smaller European textbook format), a wide inner
(gutter) margin, all text at least 12.7 mm from the edge, no bleed, chapters on right-hand pages,
running heads, a contents list, an index of the glossary terms, black links,
all fonts embedded, figures as 300 dpi RGB images without transparency and
with line styles that stay apart in black and white. ``check_pdf`` verifies
the page size and the fonts after each build.

Run ``python -m gnclab.book --help``. The PDF step needs pandoc, XeLaTeX and
makeindex (TeX Live) and the TeX Gyre fonts; ``--markdown-only`` writes the
Markdown sources without them.
"""

from __future__ import annotations

import ast
import contextlib
import hashlib
import io
import re
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from gnclab import __version__, answers, content
from gnclab.model import Module, Problem

HERE = Path(__file__).resolve().parent
BOOK_NAME = "ADCS-GNC-Textbook"
TITLE = "Spacecraft GNC and Flight Dynamics"
SUBTITLE = "A course textbook with exercises"
ANSWERS_SUBTITLE = "Answers to the numeric exercises"


MM_PER_IN = 25.4
HEADSEP_MM, HEADHEIGHT_MM, FOOTSKIP_MM = 5.5, 14 / 72 * MM_PER_IN, 9.0


@dataclass(frozen=True)
class Trim:
    """Page size and margins (millimetres) of one print format."""

    name: str
    label: str      # printed on the imprint page
    width: float
    height: float
    inner: float    # gutter side
    outer: float
    top: float      # the running head sits inside this margin
    bottom: float
    fontsize: str

    @property
    def text_width_in(self) -> float:
        return (self.width - self.inner - self.outer) / MM_PER_IN

    def geometry(self) -> str:
        return (f"paperwidth={self.width}mm,paperheight={self.height}mm,"
                f"inner={self.inner}mm,outer={self.outer}mm,top={self.top}mm,"
                f"bottom={self.bottom}mm,headheight=14pt,headsep={HEADSEP_MM}mm,"
                f"footskip={FOOTSKIP_MM}mm")


# DIN A4 (the default) is offered by Amazon KDP, BoD and Lulu. 17 x 24 cm is
# the usual smaller European textbook format (for example the preferred
# format of FAU University Press; KDP's nearest size is 16.99 x 24.41 cm).
# Margins: KDP asks for 19.1 mm inside up to 700 pages and 6.4 mm
# outside; Lulu for a 12.7 mm safety margin on every side plus 5.1 mm
# gutter. The running head and the page numbers stay 12.7 mm from the edge.
TRIMS = {
    "17x24": Trim("17x24", "17 \\texttimes{} 24 cm", 170, 240, inner=20, outer=14,
                  top=24, bottom=23, fontsize="10pt"),
    "a4": Trim("a4", "A4 (21 \\texttimes{} 29.7 cm)", 210, 297, inner=28, outer=22,
               top=28, bottom=26, fontsize="11pt"),
}
DEFAULT_TRIM = "a4"

# Lesson section headings -> textbook headings. None drops the heading and
# keeps its subsections one level up ("Read" is the body of the section).
SECTION_NAMES = {
    "Read": None,
    "See it": "Explore",
    "See it — with your own code": "Experiment with your own code",
    "Do it": "Programming exercise",
    "Derive it (paper first)": "Derivations (paper first)",
    "Drill it": "Numeric exercises",
    "Check yourself (answer aloud, no notes)": "Check yourself",
    "Go deeper (optional)": "Further reading",
    "Sources and further reading": "Further reading",
}

_FENCE = re.compile(r"^```(\w*)\s*$")
_REL_LINK = re.compile(r"\[([^\]]+)\]\((?!https?://|mailto:|#)[^)]+\)")
_CHECK = re.compile(r"""check\(\s*["']([^"']+)["']\s*\)""")
_TRY = re.compile(r"""try_it\(([^)]*)\)""")
_RECALL = re.compile(r"""recall\(\s*["']([^"']+)["']""")
_WORKED = re.compile(r"""worked_example\(\s*["']([^"']+)["']""")
_DERIVE = re.compile(r"""derive\(\s*["']([^"']+)["'][^)]*\)\s*(?:#\s*symbols?:\s*(.*))?""")
_MD_SPECIAL = re.compile(r"([\\`*_{}\[\]<>#$^~|])")


def md_escape(text: str) -> str:
    """Plain text -> Markdown that pandoc prints verbatim (no emphasis, no math)."""
    return _MD_SPECIAL.sub(r"\\\1", text)


def _seed(*parts: str) -> np.random.Generator:
    digest = hashlib.sha256(":".join(("gnclab-book", *parts)).encode()).digest()
    return np.random.default_rng(int.from_bytes(digest[:8], "little"))


def chapter_number(module: Module) -> int:
    return int(module.id[1:])


# --------------------------------------------------------------------------
# Exercises (fixed-seed drill problems)

@dataclass
class Exercise:
    number: str          # "3.14"
    lesson: str          # lesson id, "" if the concept is in no lesson
    concept: str
    problem: Problem


def exercises(module: Module) -> list[Exercise]:
    """One fixed-seed problem per drill generator, in lesson order."""
    order: list[tuple[str, str]] = []
    seen: set[str] = set()
    for lesson in module.lessons:
        for cid in lesson.concepts:
            if cid in module.concepts and cid not in seen:
                order.append((lesson.id, cid))
                seen.add(cid)
    order += [("", cid) for cid in module.concepts if cid not in seen]
    out: list[Exercise] = []
    for lesson_id, cid in order:
        for i, gen in enumerate(module.concepts[cid].generators):
            problem = gen(_seed(cid, str(i)))
            out.append(Exercise(f"{chapter_number(module)}.{len(out) + 1}", lesson_id, cid, problem))
    return out


def _prompt_md(prompt: str) -> str:
    """Drill prompt -> Markdown: indented or bracketed lines stay monospaced."""
    blocks: list[str] = []
    text: list[str] = []
    pre: list[str] = []

    def flush_text():
        if text:
            blocks.append("\\\n".join(md_escape(t.strip()) for t in text))
            text.clear()

    def flush_pre():
        if pre:
            blocks.append("```text\n" + "\n".join(pre) + "\n```")
            pre.clear()

    for line in prompt.strip("\n").splitlines():
        if not line.strip():
            flush_text()
            flush_pre()
        elif line.startswith((" ", "\t", "[")):
            flush_text()
            pre.append(line.rstrip())
        else:
            flush_pre()
            text.append(line)
    flush_text()
    flush_pre()
    return "\n\n".join(blocks)


def answer_text(problem: Problem) -> str:
    """The answer as ``gnclab drill`` prints it (precise enough to be accepted)."""
    shown = answers.fmt(problem.answer, problem.atol, problem.rtol)
    unit = f" {problem.unit}" if problem.unit else ""
    extra = " (or its negative)" if problem.sign_ambiguous else ""
    return f"{shown}{unit}{extra}"


# --------------------------------------------------------------------------
# Figures: run the explorer code of "See it" with the sliders at their defaults

@dataclass
class Figure:
    path: Path
    caption: str
    output: str = ""
    width_in: float = 4.5     # printed width


# Printed figure text is at least FONT_SCALE x its size in matplotlib
# (10 pt -> 7.5 pt). Wider figures are redrawn narrower (same fonts).
FONT_SCALE = 0.75
MAX_FIG_WIDTH = TRIMS[DEFAULT_TRIM].text_width_in / FONT_SCALE   # inches
# Line styles that tell lines apart in black-and-white print (first: as drawn).
PRINT_DASHES = ["-", "--", "-.", ":", (0, (6, 1.5, 1, 1.5, 1, 1.5)), (0, (1, 3)),
                (0, (8, 3))]


def _print_line_styles(fig) -> None:
    """Give each solid line of a 2-D plot its own dash pattern (black-and-white print).

    The colours stay. Only axes with two or more solid lines of different
    colours change; the legend follows. 3-D axes keep their style (their
    vectors carry text labels).
    """
    from matplotlib.lines import Line2D

    for ax in fig.axes:
        if getattr(ax, "name", "") == "3d":
            continue
        lines = [ln for ln in ax.get_lines() if ln.get_visible() and len(ln.get_xdata()) > 2]
        solid = [ln for ln in lines if ln.get_linestyle() == "-"]
        if len({str(ln.get_color()) for ln in solid}) < 2:
            continue
        used = {ln.get_linestyle() for ln in lines if ln.get_linestyle() not in ("-", "None", "")}
        free = [d for d in PRINT_DASHES[1:] if d not in used]
        for k, ln in enumerate(solid[1:]):
            if free:
                ln.set_linestyle(free[k % len(free)])
        legend = ax.get_legend()
        if legend is None:
            continue
        by_label = {ln.get_label(): ln for ln in lines}
        for handle, text in zip(legend.legend_handles, legend.get_texts()):
            line = by_label.get(text.get_text())
            if isinstance(handle, Line2D) and line is not None:
                handle.set_linestyle(line.get_linestyle())


def print_ready(fig) -> None:
    """Prepare a figure for print.

    Wide figures are redrawn at MAX_FIG_WIDTH (narrower, same height and
    font sizes), so that no printed text is smaller than FONT_SCALE x its
    matplotlib size. If texts then run into each other, the figure gets
    wider again in steps (smaller print) until they don't. Lines get print
    line styles.
    """
    _print_line_styles(fig)
    w, h = fig.get_size_inches()
    if w <= MAX_FIG_WIDTH:
        return
    for width in np.linspace(MAX_FIG_WIDTH, w, 5):
        fig.set_size_inches(width, h)
        _relayout(fig)
        if not text_overlaps(fig):
            return
    fig.set_size_inches(w, h)
    _relayout(fig)


def _relayout(fig) -> None:
    import warnings

    if fig.get_layout_engine() is None:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fig.tight_layout()


def _drawn_texts(fig):
    """(text, window box) of every text that the figure draws."""
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.text import Text

    FigureCanvasAgg(fig)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    hidden = set()          # tick labels of ticks outside the axis range are not drawn
    for ax in fig.axes:
        for axis in [ax.xaxis, ax.yaxis] + ([ax.zaxis] if hasattr(ax, "zaxis") else []):
            scale = axis.get_transform()    # compare in the axis scale (log axes: decades)
            lo, hi = sorted(scale.transform(list(axis.get_view_interval())))
            eps = 1e-9 * max(1.0, abs(hi - lo))
            for t in axis.get_major_ticks() + axis.get_minor_ticks():
                loc = t.get_loc()
                if loc is None or not lo - eps <= scale.transform([loc])[0] <= hi + eps:
                    hidden.update((id(t.label1), id(t.label2)))
    out = []
    for t in fig.findobj(Text):
        if id(t) in hidden or not t.get_visible() or not t.get_text().strip():
            continue
        box = t.get_window_extent(renderer)
        if box.width >= 1 and box.height >= 1:
            out.append((t.get_text(), box))
    return out


def text_overlaps(fig, max_overlap: float = 0.08) -> list[str]:
    """Texts of a figure that cover more than ``max_overlap`` of another text."""
    import itertools

    found = []
    for (a, ba), (b, bb) in itertools.combinations(_drawn_texts(fig), 2):
        ix = min(ba.x1, bb.x1) - max(ba.x0, bb.x0)
        iy = min(ba.y1, bb.y1) - max(ba.y0, bb.y0)
        if ix > 1 and iy > 1:
            small = min(ba.width * ba.height, bb.width * bb.height)
            if ix * iy > max_overlap * small:
                found.append(f"{a[:30]!r} covers {b[:30]!r} ({ix * iy / small:.0%})")
    return found


def _save_png(fig, path: Path, dpi: int) -> float:
    """300 dpi RGB PNG on white (no transparency); return its printed width (in).

    The printed width is FONT_SCALE x the saved width, at most the text
    width of the default page size.
    """
    from PIL import Image

    fig.savefig(path, dpi=dpi, bbox_inches="tight", facecolor="white",
                metadata={"Software": None})
    with Image.open(path) as im:
        rgb = Image.new("RGB", im.size, "white")
        rgb.paste(im, mask=im.getchannel("A") if im.mode == "RGBA" else None)
    rgb.save(path, dpi=(dpi, dpi))
    return round(min(rgb.width / dpi * FONT_SCALE, TRIMS[DEFAULT_TRIM].text_width_in), 2)


class _FigureRunner:
    """Runs lesson figure code headless and saves each figure it shows."""

    def __init__(self, fig_dir: Path, dpi: int = 300):
        self.fig_dir = fig_dir
        self.dpi = dpi
        self.current: str | None = None
        self.sliders = False
        self.figures: list[Figure] = []
        self._out = io.StringIO()

    def _save_open(self, stem: str) -> None:
        import matplotlib.pyplot as plt

        for num in plt.get_fignums():
            fig = plt.figure(num)
            path = self.fig_dir / f"{stem}-{len(self.figures) + 1}.png"
            print_ready(fig)
            width = _save_png(fig, path, self.dpi)
            caption = self._caption()
            self.figures.append(Figure(path, caption, width_in=width))
            plt.close(fig)

    def _caption(self) -> str:
        if not self.current:
            return ""
        func = self._funcs.get(self.current)
        doc = (func.__doc__ or "").strip().split("\n\n")[0] if func else ""
        doc = " ".join(doc.split())
        text = f"`{self.current}()`" + (f": {md_escape(doc)}" if doc else "")
        if self.sliders:
            text += " Shown at the default slider settings; move the sliders in the lesson notebook."
        return text

    @contextlib.contextmanager
    def patched(self, stem: str):
        import importlib

        import ipywidgets
        import matplotlib
        import matplotlib.pyplot as plt

        matplotlib.use("Agg")
        self._funcs = {}
        self.wrappers = {}
        undo = []
        runner = self

        def interact(fn, **widgets):
            runner.sliders = True
            return fn(**{k: getattr(w, "value", w) for k, w in widgets.items()})

        def show(*_a, **_k):
            runner._flush_output()
            runner._save_open(stem)

        def wrap(name, fn):
            def inner(*a, **k):
                if runner.current is not None:
                    return fn(*a, **k)
                runner.current, runner.sliders = name, False
                try:
                    return fn(*a, **k)
                finally:
                    runner._flush_output()
                    runner._save_open(stem)
                    runner.current = None
            inner.__doc__ = fn.__doc__
            inner._book_name = name
            runner.wrappers[name] = inner
            return inner

        # Import every viz module before wrapping: a module that imports a
        # function of another one must bind the original, not a wrapper of
        # this runner (it would save later figures under this lesson's name).
        mods = [importlib.import_module(m) for m in _viz_modules()]
        for mod in mods:
            modname = mod.__name__
            for name, fn in list(vars(mod).items()):
                if callable(fn) and not name.startswith("_") and getattr(fn, "__module__", "") == modname:
                    self._funcs[name] = fn
                    undo.append((mod, name, fn))
                    setattr(mod, name, wrap(name, fn))
        undo.append((ipywidgets, "interact", ipywidgets.interact))
        ipywidgets.interact = interact
        undo.append((plt, "show", plt.show))
        plt.show = show
        try:
            with contextlib.redirect_stdout(self._out):
                yield
                self._flush_output()
                self._save_open(stem)
        finally:
            for obj, name, value in reversed(undo):
                setattr(obj, name, value)

    def _flush_output(self) -> None:
        text = self._out.getvalue()
        self._out.seek(0)
        self._out.truncate()
        if text.strip() and self.figures:
            self.figures[-1].output += text
        elif text.strip():
            self._pending = getattr(self, "_pending", "") + text


def _viz_modules() -> list[str]:
    pkg = HERE.parent
    return sorted(f"gnclab.{p.stem}" for p in pkg.glob("viz*.py"))


def run_figure_code(code: str, fig_dir: Path, stem: str,
                    namespace: dict | None = None) -> list[Figure]:
    """Execute one lesson code block; return the figures it drew.

    ``namespace`` carries names from block to block, like notebook cells.
    """
    runner = _FigureRunner(fig_dir)
    source = "\n".join(line for line in code.splitlines() if not line.lstrip().startswith("%"))
    ns = {"__name__": "__book__"} if namespace is None else namespace
    with runner.patched(stem):
        for key, value in ns.items():   # names an earlier cell imported
            if getattr(value, "_book_name", None) in runner.wrappers:
                ns[key] = runner.wrappers[value._book_name]
        exec(compile(source, f"<{stem}>", "exec"), ns)  # noqa: S102
    return runner.figures


_VIZ_IMPORT = re.compile(r"^\s*from gnclab\.viz\w* import ([\w, ]+)", re.M)


def _is_figure_code(code: str, known: set[str]) -> bool:
    """Code that draws an explorer figure and needs none of the learner's code."""
    if "workspace" in code:
        return False
    for names in _VIZ_IMPORT.findall(code):
        known.update(n.strip() for n in names.split(",") if n.strip())
    return any(re.search(rf"\b{re.escape(n)}\(", code) for n in known)


# --------------------------------------------------------------------------
# Function contracts of the programming exercises (from the pristine stubs)

def _stub_functions(module_id: str) -> dict[str, tuple[str, str, str]]:
    """name -> (stub file name, signature line(s), docstring)."""
    out: dict[str, tuple[str, str, str]] = {}
    for path in sorted((HERE.parent / "stubs").glob(f"{module_id}_*.py")):
        src = path.read_text(encoding="utf-8")
        tree = ast.parse(src)
        lines = src.splitlines()
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and not node.name.startswith("_"):
                body0 = node.body[0]
                sig = "\n".join(lines[node.lineno - 1: body0.lineno - 1]).rstrip()
                doc = ast.get_docstring(node) or ""
                out[node.name] = (path.name, sig, doc)
    return out


def _contracts_md(text: str, module_id: str) -> str:
    """Listings of the stub contracts for the functions named in ``text``."""
    funcs = _stub_functions(module_id)
    named = [n for n in dict.fromkeys(re.findall(r"`(\w+)`", text)) if n in funcs]
    if not named:
        return ""
    files = sorted({funcs[n][0] for n in named})
    parts = [f"Function contracts (from `workspace/{'`, `workspace/'.join(files)}`):", ""]
    for name in named:
        _file, sig, doc = funcs[name]
        body = sig + "\n" + "\n".join("    " + ln if ln else "" for ln in
                                      ['"""' + doc.split("\n")[0], *doc.split("\n")[1:], '"""'])
        parts += ["```python", body, "```", ""]
    return "\n".join(parts)


# --------------------------------------------------------------------------
# Lessons

@dataclass
class _Ctx:
    module: Module
    lesson_index: int
    fig_dir: Path
    figures: bool
    drill_range: str
    fig_count: list[int] = field(default_factory=lambda: [0])
    viz_names: set[str] = field(default_factory=set)
    namespace: dict = field(default_factory=lambda: {"__name__": "__book__"})


def _clean_text(line: str) -> str:
    return _REL_LINK.sub(r"\1", line)


def _code_md(lang: str, code: str, section: str | None, ctx: _Ctx) -> str:
    lesson = ctx.module.lessons[ctx.lesson_index]
    if lang == "python":
        tries = _TRY.findall(code)
        if tries and "from gnclab import try_it" in code:
            ids = [i for args in tries for i in re.findall(r"""["']([^"']+)["']""", args)]
            return _box("**Quick check:** " + ", ".join(f"`gnclab drill {i}`" for i in ids)
                        + " (one problem each; the answer and the reason come after).")
        recall_ids = _RECALL.findall(code)
        if recall_ids and "from gnclab import recall" in code:
            from gnclab.drills import prerequisites
            rows = []
            for lid in recall_ids:
                titles = "; ".join(md_escape(content.concept(c).title) for c in prerequisites(lid))
                rows.append(f"**Recall first:** `gnclab recall {lid}` (one problem each, from "
                            f"earlier lessons: {titles}).")
            return _box("\n\n".join(rows))
        worked_ids = _WORKED.findall(code)
        if worked_ids and "from gnclab import worked_example" in code:
            from gnclab import worked
            parts = []
            for lid in worked_ids:
                text = worked.full_text(worked.example(lid, worked.FULL_SEED))
                parts.append(f"```text\n{text}\n```\n\n**Your turn:** `gnclab worked {lid}` "
                             "(new numbers; the last steps are yours).")
            return _box("\n\n".join(parts))
        checks = _CHECK.findall(code)
        if checks and "from gnclab import check" in code:
            return _box("\n\n".join(f"**Check your code:** `gnclab check {c}`" for c in checks))
        derives = _DERIVE.findall(code)
        if derives and "from gnclab import derive" in code:
            rows = []
            for item, symbols in derives:
                sym = f" (symbols: {md_escape(symbols.strip())})" if symbols.strip() else ""
                rows.append(f"- `gnclab derive {item} \"<your result>\"`{sym}")
            return _box("**Check your results:**\n\n" + "\n".join(rows))
        if ctx.figures and section == "See it" and _is_figure_code(code, ctx.viz_names):
            stem = f"{lesson.id.replace('.', '-')}-{ctx.fig_count[0]}"
            ctx.fig_count[0] += 1
            figs = run_figure_code(code, ctx.fig_dir, stem, ctx.namespace)
            if figs:
                out = []
                for fig in figs:
                    out.append(f"![{fig.caption}](fig/{fig.path.name}){{width={fig.width_in}in}}")
                    output = "\n".join(fig.output.strip("\n").splitlines()[:30])
                    if output:
                        out.append("```text\n" + output + "\n```")
                return "\n\n".join(out)
        code = "\n".join(ln for ln in code.splitlines() if not ln.lstrip().startswith("%"))
    return f"```{lang}\n{code.strip(chr(10))}\n```"


def _box(md: str) -> str:
    """A "check your work" box (print.lua)."""
    return f"::: check\n{md}\n:::"


def lesson_md(module: Module, index: int, fig_dir: Path, *, figures: bool = True,
              drill_range: str = "") -> str:
    """One lesson Markdown file -> one textbook section."""
    lesson = module.lessons[index]
    src = (content_root() / lesson.source).read_text(encoding="utf-8")
    ctx = _Ctx(module, index, fig_dir, figures, drill_range)
    out: list[str] = []
    section: str | None = None
    lines = src.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        m = _FENCE.match(line)
        if m:
            lang, body = m.group(1), []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                body.append(lines[i])
                i += 1
            i += 1
            if section != "Drill it":
                out += ["", _code_md(lang, "\n".join(body), section, ctx), ""]
            continue
        if line.startswith("# "):
            title = re.sub(r"^#\s+M\d\d\s*·\s*L\d+\s*[—-]\s*", "", line).strip()
            out.append(f"## {title} {{#{lesson.id.replace('.', '-')}}}")
        elif line.startswith("## "):
            section = line[3:].strip()
            if section not in SECTION_NAMES:
                raise ValueError(f"{lesson.source}: unknown section {section!r}")
            name = SECTION_NAMES[section]
            if name:
                out.append(f"### {name}")
            if section == "Drill it":
                rng = ctx.drill_range
                ref = f"Exercises {rng} at the end of this chapter" if rng else \
                    "The exercises at the end of this chapter"
                out += ["", f"{ref} drill this lesson (answers in the separate answer "
                        f"booklet). For fresh random numbers: `gnclab drill {lesson.id}`."]
        elif line.startswith("### "):
            level = "###" if SECTION_NAMES.get(section, "x") is None else "####"
            out.append(f"{level} {line[4:].strip()}")
        elif line.strip() == "---":
            out.append("")
        elif section == "Drill it":
            pass   # replaced by the pointer above
        else:
            out.append(_clean_text(line))
        i += 1
        if section == "Do it" and (i >= len(lines) or lines[i].startswith("## ")):
            block = "\n".join(out[_last_heading(out):])
            contracts = _contracts_md(block, module.id)
            if contracts:
                out += ["", contracts]
    return "\n".join(out).strip() + "\n"


def _last_heading(out: list[str]) -> int:
    for j in range(len(out) - 1, -1, -1):
        if out[j].startswith("### "):
            return j
    return 0


def content_root() -> Path:
    from gnclab.paths import repo_root
    return repo_root()


# --------------------------------------------------------------------------
# Chapters and the two books

def _shift_headings(md: str, by: int) -> tuple[str, str]:
    """Drop the first H1 (returned as title) and push other headings down."""
    title = ""
    out = []
    fence = False
    for line in md.splitlines():
        if line.startswith("```"):
            fence = not fence
        if not fence and re.match(r"^#{1,6} ", line):
            hashes, text = line.split(" ", 1)
            if len(hashes) == 1 and not title:
                title = text.strip()
                continue
            line = "#" * min(6, len(hashes) + by) + " " + text
        out.append(_clean_text(line))
    return title, "\n".join(out).strip() + "\n"


def _ranges(exs: list[Exercise], lesson_id: str) -> str:
    nums = [e.number for e in exs if e.lesson == lesson_id]
    if not nums:
        return ""
    return nums[0] if len(nums) == 1 else f"{nums[0]}–{nums[-1]}"


def chapter_md(module: Module, fig_dir: Path, *, figures: bool = True) -> str:
    exs = exercises(module)
    parts = [f"# {module.title} {{#{module.id}}}", "", md_escape(module.summary.strip()), ""]
    for i, lesson in enumerate(module.lessons):
        parts.append(lesson_md(module, i, fig_dir, figures=figures,
                               drill_range=_ranges(exs, lesson.id)))
    parts += ["## Exercises", "",
              "The numeric exercises are drill problems with fixed numbers; the answers "
              "are in the separate answer booklet. The derivation problems and the "
              "programming exercises have no printed answers: check them with the "
              "commands given."]
    titles = {lesson.id: lesson.title for lesson in module.lessons}
    current = None
    for ex in exs:
        if ex.lesson != current:
            current = ex.lesson
            parts += ["", f"### {titles.get(current, 'More practice')}", ""]
        concept = module.concepts[ex.concept].title
        unit = f" (unit: {md_escape(ex.problem.unit)})" if ex.problem.unit else ""
        parts += ["::: exercise", f"**Exercise {ex.number}** *({md_escape(concept)}{unit})*", "",
                  _prompt_md(ex.problem.prompt), ":::", ""]
    if module.derivations:
        parts += ["### Derivation problems", "",
                  "Work on paper, then check the final result with "
                  "`gnclab derive <id> \"<your result>\"`.", ""]
        for d in module.derivations.values():
            sym = ", ".join(d.symbols)
            parts += ["::: exercise", f"**{d.id}** *(Section {_section_ref(module, d.lesson)}; "
                      f"symbols: {md_escape(sym)})*", "", md_escape(d.prompt.strip()), ":::", ""]
    parts += ["### Programming problems", ""]
    for lesson in module.lessons:
        parts.append(f"- {md_escape(lesson.title)}: implement the functions of the "
                     f"programming exercise in Section {_section_ref(module, lesson.id)}; "
                     f"check with `gnclab check {lesson.id}`.")
    project = content_root() / module.project
    if project.exists():
        ptitle, pbody = _shift_headings(project.read_text(encoding="utf-8"), 2)
        ptitle = re.sub(r"^M\d\d project\s*[—-]\s*", "", ptitle)
        parts += ["", f"## Chapter project: {ptitle}", "",
                  f"*Homework project. Review it yourself against the acceptance criteria; "
                  f"the module exam is `gnclab exam {module.id}`.*",
                  "", pbody]
    return "\n".join(parts).strip() + "\n"


def _section_ref(module: Module, lesson_id: str) -> str:
    for i, lesson in enumerate(module.lessons):
        if lesson.id == lesson_id:
            return f"{chapter_number(module)}.{i + 1}"
    return lesson_id


def _front_md(answers_book: bool) -> str:
    if answers_book:
        return (
            "# How to use this booklet {.unnumbered}\n\n"
            "This booklet gives the answers to the numbered numeric exercises of the "
            "textbook, as `gnclab drill` prints them after an attempt: the value, "
            "then the governing relation. Try each exercise first. The tolerance is "
            "0.2 % of the answer unless the exercise says otherwise.\n\n"
            "It has no answers to the derivation problems, the programming exercises, "
            "the chapter projects or the module exams. Check those with `gnclab derive`, "
            "`gnclab check`, a self-review against the project's acceptance criteria, and "
            "`gnclab exam`.\n"
        )
    return (
        "# How to use this book {.unnumbered}\n\n"
        "Each chapter is one module of the course. Each section is one lesson. A "
        "section has the same parts as the lesson notebook:\n\n"
        "- the text, with the conventions and definitions you need;\n"
        "- **Explore**: figures from the lesson's explorers (in the notebook you can "
        "move the sliders);\n"
        "- **Programming exercise**: the functions you implement in `workspace/`, with "
        "their contracts, and the command that grades them;\n"
        "- **Derivations**: paper first, then check the final result;\n"
        "- **Check yourself**: answer aloud, without notes.\n\n"
        "Each chapter ends with **exercises** (numeric problems, derivation problems, "
        "programming problems) and a **chapter project** to hand in as homework.\n\n"
        "How to check your work:\n\n"
        "| Work | Check |\n| --- | --- |\n"
        "| Numeric exercise | the separate answer booklet, or fresh numbers with `gnclab drill` |\n"
        "| Derivation | `gnclab derive <id> \"<your result>\"` |\n"
        "| Programming exercise | `gnclab check <lesson>` |\n"
        "| Chapter project | self-review against its acceptance criteria |\n"
        "| Whole chapter | `gnclab exam <module>`: the module exam, offline (10 questions, "
        "7/10 passes) |\n\n"
        "The book prints no derivation results and no reference code on purpose: "
        "the key step of each exercise is yours. Source references such as "
        "\"M&C Eq. 2.81\" point to the books listed in the glossary.\n"
    )


def _appendix_md() -> str:
    parts = ["\\appendix", ""]
    for name, title in (("conventions.md", "Conventions"), ("glossary.md", "Glossary")):
        path = content_root() / "docs" / name
        if path.exists():
            _t, body = _shift_headings(path.read_text(encoding="utf-8"), 0)
            parts += [f"# {title}", "", body, ""]
    return "\n".join(parts)


# Title pages, contents and "How to use" (the PDF); \gnclabtitlepages is
# defined in the generated <book>-meta.tex.
_FRONT = ["\\frontmatter", "", "\\gnclabtitlepages", "", "\\tableofcontents", ""]


def book_md(fig_dir: Path, *, figures: bool = True, modules: list[str] | None = None) -> str:
    mods = [m for mid, m in content.MODULES.items() if not modules or mid in modules]
    parts = [*_FRONT, _front_md(False), "\\mainmatter", ""]
    parts += [chapter_md(m, fig_dir, figures=figures) for m in mods]
    parts.append(_appendix_md())
    parts += ["\\backmatter", "", "\\printindex", ""]
    return with_index("\n\n".join(parts))


def _norm(text: str) -> str:
    """Text -> form for spotting a derivation result in printed text.

    Ignores spacing, backslashes, ``*``, brackets and underscores, and reads
    ``**`` as ``^``, so that "3*mu/R**3*(I3 - I2)" and "3 mu/R^3 (I3-I2)" match.
    """
    return re.sub(r"[\s\\*()\[\]{}_]", "", text.replace("**", "^"))


def safe_why(why: str, module: Module) -> str:
    """The drill's "why" line, or "" if it states a derivation result.

    The booklet never prints what ``gnclab derive`` checks against.
    """
    printed = _norm(why)
    for d in module.derivations.values():
        if _norm(d.target) in printed:
            return ""
    return why


# --------------------------------------------------------------------------
# Index: the glossary terms, where they appear in the text

def glossary_terms() -> list[str]:
    """Terms of the glossary tables (not the reference books), "A / B" split."""
    path = content_root() / "docs" / "glossary.md"
    if not path.exists():
        return []
    terms: list[str] = []
    heading = ""
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            heading = line[3:].strip()
        elif line.startswith("| ") and heading != "Reference literature":
            cell = line.split("|")[1].strip()
            if cell in ("Term", "---") or set(cell) <= {"-"}:
                continue
            terms += [t.strip() for t in cell.split(" / ") if t.strip()]
    return list(dict.fromkeys(terms))


def _term_pattern(term: str) -> re.Pattern:
    """Abbreviations match as written; words match in any case (plural "s" too)."""
    word = re.escape(term)
    if term[1:] == term[1:].lower() and not re.search(r"\d", term):
        return re.compile(rf"(?<![\w\\]){word}s?(?![\w])", re.I)
    return re.compile(rf"(?<![\w\\]){word}(?![\w])")


def _index_key(term: str) -> str:
    """makeindex entry: sort key@text; makeindex's special characters quoted."""
    text = re.sub(r'([!@|"])', r'"\1', term).replace("&", r"\&")
    key = re.sub(r"[^A-Za-z0-9 '-]", "", term.replace("Δ", "Delta")).strip() or term
    return f"{key}@{text}" if key != term else text


_INDEX_SKIP = re.compile(r"^\s*(\||!\[|:::|\\|#|<!--)")
_INDEX_PROTECTED = re.compile(
    r"(\\\$|`[^`\n]*`|\$\$.*?\$\$|\$[^$\n]+?\$|\]\([^)]*\)|<https?://[^>]*>|https?://\S+"
    r"|\{#[^}]*\}|\{width=[^}]*\}|\\\w+(?:\{[^}]*\})?)", re.S)


def with_index(md: str, terms: list[str] | None = None) -> str:
    """Mark the first use of each glossary term in each section for the index.

    Code, math, links, headings, tables and figure lines stay unchanged.
    """
    terms = glossary_terms() if terms is None else terms
    patterns = [(t, _term_pattern(t)) for t in sorted(terms, key=len, reverse=True)]
    seen: set[str] = set()
    out = []
    fence = False
    for line in md.split("\n"):
        if line.startswith("```"):
            fence = not fence
        if line.startswith(("# ", "## ")) and not fence:
            seen = set()
        if fence or _INDEX_SKIP.match(line):
            out.append(line)
            continue
        parts = _INDEX_PROTECTED.split(line)
        taken: list[tuple[int, int]] = []      # spans of a longer term ("EKF" in "MEKF")
        for term, pat in patterns:
            if term in seen:
                continue
            for i in range(0, len(parts), 2):
                m = pat.search(parts[i])
                if m and not any(a <= m.start() < b for j, a, b in taken if j == i):
                    parts[i] = (parts[i][:m.end()] + f"\\index{{{_index_key(term)}}}"
                                + parts[i][m.end():])
                    taken.append((i, m.start(), m.end()))
                    seen.add(term)
                    break
        out.append("".join(parts))
    return "\n".join(out)


def answers_md(modules: list[str] | None = None) -> str:
    mods = [m for mid, m in content.MODULES.items() if not modules or mid in modules]
    parts = [*_FRONT, _front_md(True), "\\mainmatter", ""]
    for m in mods:
        parts += [f"# {m.title}", ""]
        for ex in exercises(m):
            parts += ["::: exercise", f"**{ex.number}** {md_escape(answer_text(ex.problem))}", ""]
            why = safe_why(ex.problem.why, m)
            if why:
                parts += [f"*Why:* {md_escape(why)}", ":::", ""]
            else:
                parts += ["*Why:* not printed: it is the result of a derivation problem "
                          "(check that with `gnclab derive`).", ":::", ""]
    return "\n".join(parts)


# --------------------------------------------------------------------------
# PDF

def _font_chars(name: str) -> set[int] | None:
    """Code points of a TeX Live OpenType font (None if it cannot be read)."""
    try:
        from fontTools.ttLib import TTFont
        path = subprocess.run(["kpsewhich", name], capture_output=True, text=True).stdout.strip()
        if not path:
            return None
        return set(TTFont(path, lazy=True).getBestCmap())
    except Exception:  # noqa: BLE001 - no font info: no fallback mapping
        return None


_PROTECTED = re.compile(r"(\\\$|`[^`\n]*`|\$\$.*?\$\$|\$[^$\n]+?\$)", re.S)


def with_fallback_fonts(md: str) -> str:
    """Wrap text characters that the main font (TeX Gyre Pagella) lacks in a fallback font.

    Code (DejaVu Sans Mono has the box drawing of the ASCII diagrams) and math
    (unicode-math has every symbol) are left alone. No character is made
    active: unicode-math needs some of them (for example the integral sign).
    """
    roman = _font_chars("texgyrepagella-regular.otf")
    if roman is None:
        return md
    math = _font_chars("texgyrepagella-math.otf") or set()

    def text(chunk: str) -> str:
        out = []
        for c in chunk:
            cp = ord(c)
            if cp > 127 and cp not in roman:
                font = "gnclabmathfont" if cp in math else "gnclabwidefont"
                out.append(f"\\{font}{{{c}}}")
            else:
                out.append(c)
        return "".join(out)

    def prose(chunk: str) -> str:
        parts = _PROTECTED.split(chunk)
        return "".join(p if i % 2 else text(p) for i, p in enumerate(parts))

    parts = re.split(r"(^```.*?^```)", md, flags=re.S | re.M)
    return "".join(p if i % 2 else prose(p) for i, p in enumerate(parts))


def _tex_escape(text: str) -> str:
    return re.sub(r"([&%$#_{}])", r"\\\1", text)


def _build_date() -> str:
    """Date of the sources (SOURCE_DATE_EPOCH, as in CI), else today."""
    import datetime as dt
    import os

    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    when = (dt.datetime.fromtimestamp(int(epoch), dt.timezone.utc) if epoch
            else dt.datetime.now(dt.timezone.utc))
    return when.strftime("%Y-%m-%d")


def meta_tex(title: str, subtitle: str, trim: Trim, answers_book: bool) -> str:
    """\\gnclabtitlepages: half title, title page and the imprint page."""
    t, sub = _tex_escape(title), _tex_escape(subtitle)
    big = t.replace(" and ", "\\\\ and ", 1)    # two balanced lines on the title page
    size = trim.label
    other = ("the textbook" if answers_book
             else "the separate answer booklet")
    return rf"""% Generated by gnclab.book: title pages of this PDF.
\newcommand{{\gnclabtitlepages}}{{%
  \thispagestyle{{empty}}%
  \vspace*{{0.22\textheight}}%
  {{\raggedright\sffamily\bfseries\fontsize{{20}}{{25}}\selectfont {t}\par}}%
  \cleardoublepage
  \thispagestyle{{empty}}%
  \vspace*{{0.12\textheight}}%
  {{\raggedright\sffamily
    {{\color{{gnclabaccent}}\rule{{\linewidth}}{{1.6pt}}}}\par\vspace{{18pt}}%
    {{\bfseries\fontsize{{30}}{{36}}\selectfont {big}\par}}\vspace{{12pt}}%
    {{\fontsize{{15}}{{19}}\selectfont\color{{gnclabmuted}} {sub}\par}}\vspace{{18pt}}%
    {{\color{{gnclabaccent}}\rule{{\linewidth}}{{0.6pt}}}}\par
    \vfill
    {{\large gnclab\par}}\vspace{{4pt}}%
    {{\small\color{{gnclabmuted}} Course version {__version__}\par}}}}%
  \newpage
  \thispagestyle{{empty}}%
  \vspace*{{\fill}}%
  {{\small\raggedright
    \textbf{{{t}}}\\ {sub}\par\medskip
    Course version {__version__}, built {_build_date()} from the gnclab course
    sources. The answers to the numbered exercises are in {other}.\par\medskip
    Main sources: F.\,L. Markley and J.\,L. Crassidis, \emph{{Fundamentals of Spacecraft
    Attitude Determination and Control}}, Springer, 2014 (M\&C); D.\,A. Vallado,
    \emph{{Fundamentals of Astrodynamics and Applications}}, 4th ed., Microcosm Press,
    2013.\par\medskip
    Released under the MIT License (see LICENSE in the course repository).\par\medskip
    Print format: {size}, no bleed. The figures and the text stay readable
    in black and white.\par}}%
  \cleardoublepage}}
"""


def _run(cmd: list[str], cwd: Path, log: Path | None = None) -> None:
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, errors="replace")
    if proc.returncode != 0:
        tail = log.read_text(errors="replace")[-4000:] if log and log.exists() else proc.stdout[-4000:]
        raise RuntimeError(f"{cmd[0]} failed ({proc.returncode}):\n{tail}\n{proc.stderr[-2000:]}")


def _latex_pdf(md_path: Path, title: str, subtitle: str, trim: Trim, *,
               answers_book: bool = False) -> Path:
    """Markdown -> LaTeX (pandoc) -> PDF (XeLaTeX, makeindex, XeLaTeX)."""
    for tool in ("pandoc", "xelatex", "makeindex"):
        if not shutil.which(tool):
            raise RuntimeError(f"{tool} not found: install pandoc and TeX Live (XeLaTeX), "
                               "or use --markdown-only")
    out = md_path.parent
    stem = md_path.stem
    tex_md = md_path.with_suffix(".tex.md")
    tex_md.write_text(with_fallback_fonts(md_path.read_text(encoding="utf-8")), encoding="utf-8")
    meta = out / f"{stem}-meta.tex"
    meta.write_text(meta_tex(title, subtitle, trim, answers_book), encoding="utf-8")
    tex = out / f"{stem}.tex"
    cmd = [
        "pandoc", str(tex_md), "-s", "-o", str(tex),
        "--from", "markdown+tex_math_dollars+raw_tex+autolink_bare_uris",
        "--top-level-division=chapter", "--number-sections",
        "--highlight-style", str(HERE / "print.theme"),
        "--lua-filter", str(HERE / "print.lua"),
        "--include-in-header", str(HERE / "preamble.tex"),
        "--include-in-header", str(meta),
        "-V", "documentclass=book",
        "-V", "classoption=" + ("openany" if answers_book else "openright"),
        "-V", f"fontsize={trim.fontsize}", "-V", "secnumdepth=1",
        "-V", f"geometry={trim.geometry()}",
        "-V", "mainfont=TeX Gyre Pagella", "-V", "sansfont=TeX Gyre Heros",
        "-V", "mathfont=TeX Gyre Pagella Math",
        "-V", "monofont=DejaVu Sans Mono",
        "-V", "monofontoptions=Scale=0.86,WordSpace={1,0,0}",
        "-V", "lang=en-GB",
        "-M", f"title-meta={title}", "-M", f"author-meta=gnclab",
        "-M", f"subject={subtitle}",
    ]
    _run(cmd, out)
    xelatex = ["xelatex", "-interaction=nonstopmode", "-halt-on-error", tex.name]
    log = out / f"{stem}.log"
    _run(xelatex, out, log)
    idx = out / f"{stem}.idx"
    if idx.exists():
        _run(["makeindex", "-q", "-s", str(HERE / "index.ist"), idx.name], out)
    for _ in range(3):   # contents, index and page references settle
        _run(xelatex, out, log)
        text = log.read_text(errors="replace")
        if "Rerun to get" not in text and "Label(s) may have changed" not in text:
            break
    return out / f"{stem}.pdf"


# --------------------------------------------------------------------------
# Print checks of the finished PDF (poppler-utils: pdfinfo, pdffonts)

def check_pdf(pdf: Path, trim: Trim) -> list[str]:
    """Problems a print-on-demand upload would reject: page size, fonts."""
    problems: list[str] = []
    for tool in ("pdfinfo", "pdffonts"):
        if not shutil.which(tool):
            return [f"{tool} not found (poppler-utils): print check skipped"]
    info = subprocess.run(["pdfinfo", "-f", "1", "-l", "100000", str(pdf)],
                          capture_output=True, text=True).stdout
    want = (trim.width / MM_PER_IN * 72, trim.height / MM_PER_IN * 72)
    sizes = re.findall(r"^Page\s+(\d+) size:\s+([\d.]+) x ([\d.]+) pts", info, re.M)
    if not sizes:
        problems.append("no page sizes found")
    for page, w, h in sizes:
        if abs(float(w) - want[0]) > 1 or abs(float(h) - want[1]) > 1:
            problems.append(f"page {page}: {w} x {h} pt, not {want[0]:.0f} x {want[1]:.0f} pt")
            break
    fonts = subprocess.run(["pdffonts", str(pdf)], capture_output=True, text=True).stdout
    for row in fonts.splitlines()[2:]:
        cols = row.split()
        # name type [type2] encoding emb sub uni object ID
        if len(cols) >= 7 and cols[-5] != "yes":
            problems.append(f"font not embedded: {cols[0]}")
        if "Type 3" in row:
            problems.append(f"Type 3 font: {cols[0]}")
    return problems


def build(out_dir: Path, *, pdf: bool = True, figures: bool = True,
          modules: list[str] | None = None, trim: str = DEFAULT_TRIM) -> list[Path]:
    """Write the book and the answer booklet (Markdown, and PDF if ``pdf``)."""
    page = TRIMS[trim]
    out_dir = Path(out_dir).resolve()   # pandoc and XeLaTeX run inside out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    fig_dir = out_dir / "fig"
    fig_dir.mkdir(exist_ok=True)
    book = out_dir / f"{BOOK_NAME}.md"
    key = out_dir / f"{BOOK_NAME}-Answers.md"
    book.write_text(book_md(fig_dir, figures=figures, modules=modules), encoding="utf-8")
    key.write_text(answers_md(modules), encoding="utf-8")
    written = [book, key]
    if pdf:
        pdfs = [_latex_pdf(book, TITLE, SUBTITLE, page),
                _latex_pdf(key, TITLE, ANSWERS_SUBTITLE, page, answers_book=True)]
        for path in pdfs:
            problems = check_pdf(path, page)
            if problems and not problems[0].endswith("print check skipped"):
                raise RuntimeError(f"{path.name} is not print-ready: " + "; ".join(problems))
        written += pdfs
    return written
