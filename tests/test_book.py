"""The printable textbook (gnclab/book): content, no spoilers, determinism.

The PDF step (pandoc + XeLaTeX) runs in .github/workflows/book.yml. These
tests check the Markdown that goes into it, so they need no TeX.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from gnclab import book, content


@pytest.fixture(scope="module")
def indexed_text(tmp_path_factory):
    return book.book_md(tmp_path_factory.mktemp("fig"), figures=False)


@pytest.fixture(scope="module")
def book_text(indexed_text):
    """The book without the index marks (spoiler checks compare plain text)."""
    return re.sub(r"\\index\{[^}]*\}", "", indexed_text)


@pytest.fixture(scope="module")
def answers_text():
    return book.answers_md()


_norm = book._norm  # ignores spacing, "*", brackets, "_"; reads "**" as "^"


def test_every_module_and_lesson_is_in_the_book(book_text):
    """One chapter per module, one section per lesson, one project per chapter."""
    for module in content.MODULES.values():
        assert f"# {module.title} {{#{module.id}}}" in book_text
        for lesson in module.lessons:
            assert f"{{#{lesson.id.replace('.', '-')}}}" in book_text, lesson.id
    n = len(content.MODULES)
    assert book_text.count("\n## Exercises\n") == n
    assert book_text.count("\n## Chapter project: ") == n


def test_no_notebook_code_for_the_checks(book_text):
    """check()/derive() cells become printed commands."""
    assert "from gnclab import check" not in book_text
    assert "from gnclab import derive" not in book_text
    assert "`gnclab check m01.L1`" in book_text
    assert "`gnclab derive m01.D1 \"<your result>\"`" in book_text


def test_no_derivation_targets_or_interview_key_points(book_text, answers_text):
    """Neither PDF prints what `gnclab derive` and the examiner check against."""
    printed = _norm(book_text + answers_text)
    for module in content.MODULES.values():
        for d in module.derivations.values():
            assert _norm(d.target) not in printed, d.id
        for q in module.interview:
            for point in q.key_points:
                if len(point) > 30:
                    assert _norm(point) not in printed, q.id


def test_answer_booklet_matches_the_exercises(book_text, answers_text):
    """Every numbered exercise has exactly one answer, under the same number."""
    asked = re.findall(r"^\*\*Exercise (\d+\.\d+)\*\*", book_text, re.M)
    answered = re.findall(r"^\*\*(\d+\.\d+)\*\* ", answers_text, re.M)
    assert asked == answered
    total = sum(len(c.generators) for m in content.MODULES.values() for c in m.concepts.values())
    assert len(asked) == total


def test_exercises_are_deterministic():
    """Two builds print the same numbers, so the booklet fits every printed book."""
    for module in content.MODULES.values():
        a = [(e.number, e.problem.prompt) for e in book.exercises(module)]
        b = [(e.number, e.problem.prompt) for e in book.exercises(module)]
        assert a == b


def test_book_has_no_answers(book_text):
    """The answers and the 'why' lines are only in the separate booklet."""
    assert "*Why:*" not in book_text
    module = content.MODULES["m01"]
    for ex in book.exercises(module):
        assert ex.problem.why not in book_text


def test_programming_exercise_shows_the_contracts(book_text):
    """The stub signatures (not code from workspace/) are printed."""
    assert "Function contracts (from `workspace/m01_attitude.py`)" in book_text
    assert "def quat_to_dcm(" in book_text
    assert "NotImplementedError" not in book_text


def test_figures_run_like_notebook_cells(tmp_path, monkeypatch):
    """A later cell can use a name that an earlier cell imported."""
    monkeypatch.setenv("MPLBACKEND", "Agg")
    module = content.MODULES["m01"]
    index = next(i for i, les in enumerate(module.lessons) if les.id == "m01.L2")
    text = book.lesson_md(module, index, tmp_path)
    figs = re.findall(r"!\[(`\w+\(\)`[^\]]*)\]\(fig/([\w-]+\.png)\)", text)
    assert [caption.split("`")[1] for caption, _ in figs] == ["euler_explorer()", "gimbal_lock_rates()"]
    for _caption, name in figs:
        assert (tmp_path / name).stat().st_size > 1000
    assert "default slider settings" in figs[0][0]


def test_md_escape_prints_drill_text_verbatim():
    assert book.md_escape("a*b_c $x$ [1, 2] <x>") == r"a\*b\_c \$x\$ \[1, 2\] \<x\>"


def test_fallback_fonts_leave_math_and_code_alone(monkeypatch):
    """Only prose characters get a fallback font; math and code are unchanged."""
    monkeypatch.setattr(book, "_font_chars",
                        lambda name: set() if "math" not in name else {ord("≤")})
    md = "a ≤ b and ─\n\n$x ≤ y$ `≤`\n\n```text\n─ ≤\n```\n"
    out = book.with_fallback_fonts(md)
    assert out.startswith("a \\gnclabmathfont{≤} b and \\gnclabwidefont{─}")
    assert "$x ≤ y$ `≤`" in out
    assert "```text\n─ ≤\n```" in out


def test_book_workflow_is_pinned_and_runs_after_each_release():
    from pathlib import Path

    wfs = Path(__file__).resolve().parents[1] / ".github" / "workflows"
    wf = (wfs / "book.yml").read_text(encoding="utf-8")
    for line in wf.splitlines():
        if "uses:" in line:
            ref = line.split("@", 1)[1].split()[0]
            assert len(ref) == 40, f"action not pinned to a commit SHA: {line}"
    top = wf.split("jobs:", 1)[0]
    assert "permissions:\n  contents: read" in top
    assert "python -m gnclab.book" in wf
    release = (wfs / "release.yml").read_text(encoding="utf-8")
    job = release.split("\n  textbook:\n", 1)[1]
    assert "uses: ./.github/workflows/book.yml" in job
    assert "tag: ${{ needs.desktop-version.outputs.tag }}" in job


def test_no_drill_text_states_a_derivation_result():
    """`gnclab drill` (and so the answer booklet) never prints a derivation target.

    Spacing, "*", brackets and "**" vs "^" are ignored, and every module's
    targets are checked (a later module's drill must not print an earlier
    module's derivation result either).
    """
    import numpy as np

    targets = {d.id: _norm(d.target) for m in content.MODULES.values()
               for d in m.derivations.values()}
    for module in content.MODULES.values():
        for concept in module.concepts.values():
            for gen in concept.generators:
                rng = np.random.default_rng(5)
                for _ in range(5):
                    p = gen(rng)
                    text = _norm(p.prompt + p.why)
                    for d, t in targets.items():
                        assert t not in text, f"{concept.id} states {d}"


def test_relative_output_folder(tmp_path, monkeypatch):
    """`--out build/book` works: pandoc runs inside the output folder."""
    calls = []

    def latex_pdf(md, *_a, **_k):
        calls.append(md)
        return md.with_suffix(".pdf")

    monkeypatch.setattr(book, "_latex_pdf", latex_pdf)
    monkeypatch.setattr(book, "check_pdf", lambda *_a: [])
    monkeypatch.chdir(tmp_path)
    book.build(book.Path("build/book"), figures=False, modules=["m01"])
    assert calls and all(md.is_absolute() and md.exists() for md in calls)


def test_book_points_to_the_offline_exam(book_text, answers_text):
    """The module exam needs no Claude: the book names `gnclab exam`, not /examine."""
    assert "`gnclab exam m01`" in book_text and "`gnclab exam <module>`" in book_text
    assert "Review: `/examine" not in book_text
    assert "`/examine`" not in answers_text and "`gnclab exam`" in answers_text


# --------------------------------------------------------------------------
# Print layout (PDF build in .github/workflows/book.yml)

def test_trim_margins_meet_print_on_demand_rules():
    """European page sizes; KDP inside margin up to 700 pages (19.1 mm), Lulu 12.7 mm safety + 5.1 mm gutter."""
    assert set(book.TRIMS) == {"17x24", "a4"} and book.DEFAULT_TRIM == "a4"
    assert (book.TRIMS["17x24"].width, book.TRIMS["17x24"].height) == (170, 240)
    assert (book.TRIMS["a4"].width, book.TRIMS["a4"].height) == (210, 297)
    for t in book.TRIMS.values():
        assert t.inner >= 19.1 and t.inner >= 12.7 + 5.1 and t.outer >= 12.7
        # running head and page number stay 12.7 mm from the edge
        assert t.top - book.HEADSEP_MM - book.HEADHEIGHT_MM >= 12.7
        assert t.bottom - book.FOOTSKIP_MM >= 12.7
        assert f"paperwidth={t.width}mm" in t.geometry() and f"inner={t.inner}mm" in t.geometry()
    t = book.TRIMS[book.DEFAULT_TRIM]
    assert book.MAX_FIG_WIDTH * book.FONT_SCALE == pytest.approx(t.text_width_in)


def test_index_marks_glossary_terms_in_prose_only():
    terms = book.glossary_terms()
    assert {"DCM", "MEKF", "Monte Carlo", "J2"} <= set(terms)
    assert "M&C" not in terms           # reference literature is not indexed
    md = ("# Ch\n\nThe DCM and the MEKF.\n\n`DCM` $DCM$ [MEKF](https://x.org/MEKF)\n\n"
          "```text\nDCM\n```\n\n| DCM | x |\n\nDCM again.\n\n## Next\n\nDCM.\n")
    out = book.with_index(md, ["DCM", "MEKF", "EKF"])
    assert "The DCM\\index{DCM} and the MEKF\\index{MEKF}." in out
    assert "\\index{EKF}" not in out            # "EKF" inside "MEKF" is not an EKF
    assert "`DCM` $DCM$ [MEKF](https://x.org/MEKF)" in out
    assert "```text\nDCM\n```" in out and "| DCM | x |" in out
    assert "DCM again." in out                  # once per section
    assert out.endswith("DCM\\index{DCM}.\n")   # again in the next section


def test_book_has_title_pages_contents_and_index(indexed_text):
    assert indexed_text.startswith("\\frontmatter")
    assert "\\gnclabtitlepages" in indexed_text and "\\tableofcontents" in indexed_text
    assert indexed_text.rstrip().endswith("\\printindex")
    assert indexed_text.count("\\index{") > 100
    meta = book.meta_tex(book.TITLE, book.SUBTITLE, book.TRIMS["17x24"], answers_book=False)
    assert "\\newcommand{\\gnclabtitlepages}" in meta and "17 \\texttimes{} 24 cm" in meta


def test_exercises_are_fenced_for_the_print_filter(book_text, answers_text):
    assert book_text.count("::: exercise\n**Exercise ") == len(
        re.findall(r"^\*\*Exercise ", book_text, re.M))
    assert "::: check\n**Check your code:**" in book_text
    labels = re.findall(r"^\*\*(?:(?:Entry|Recall|Check|Worked|Review) )?\d+\.\d+\*\* ", answers_text, re.M)
    assert answers_text.count("::: exercise\n**") == len(labels)
    lua = (Path(book.__file__).parent / "print.lua").read_text(encoding="utf-8")
    for name in ("gnclabcheck", "gnclabexercise", "gnclabdisplay", "allowbreak"):
        assert name in lua


def test_print_ready_narrows_wide_figures_and_dashes_lines(monkeypatch):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    with matplotlib.rc_context():
        matplotlib.style.use("default")
        fig, ax = plt.subplots(1, 3, figsize=(13, 4))
        x = np.linspace(0, 1, 20)
        for k in range(3):
            ax[0].plot(x, x * k, label=f"line {k}")
        ax[0].legend()
        book.print_ready(fig)
        assert fig.get_size_inches()[0] == pytest.approx(book.MAX_FIG_WIDTH)
        styles = [ln.get_linestyle() for ln in ax[0].get_lines()]
        assert styles[0] == "-" and len(set(styles)) == 3
        legend = [h.get_linestyle() for h in ax[0].get_legend().legend_handles]
        assert legend == styles
        plt.close(fig)


def test_figures_are_rgb_png_at_print_resolution(tmp_path, monkeypatch):
    from PIL import Image

    monkeypatch.setenv("MPLBACKEND", "Agg")
    module = content.MODULES["m01"]
    index = next(i for i, les in enumerate(module.lessons) if les.id == "m01.L2")
    text = book.lesson_md(module, index, tmp_path)
    for name, width in re.findall(r"\]\(fig/([\w-]+\.png)\)\{width=([\d.]+)in\}", text):
        with Image.open(tmp_path / name) as im:
            assert im.mode == "RGB"
            assert im.width / float(width) >= 300 * 0.99   # >= 300 dpi as printed
        assert float(width) <= book.TRIMS[book.DEFAULT_TRIM].text_width_in


def test_check_pdf_reports_page_size_and_fonts(monkeypatch, tmp_path):
    outputs = {
        "pdfinfo": "Page    1 size: 481.89 x 680.31 pts\nPage    2 size: 595.28 x 841.89 pts (A4)\n",
        "pdffonts": ("name type encoding emb sub uni object ID\n---- ---\n"
                     "ABC+Pagella CID Type 0C Identity-H yes yes yes 4 0\n"
                     "Foo Type 3 Custom no no no 9 0\n"),
    }

    class Done:
        def __init__(self, out):
            self.stdout = out

    monkeypatch.setattr(book.shutil, "which", lambda tool: "/usr/bin/" + tool)
    monkeypatch.setattr(book.subprocess, "run", lambda cmd, **_k: Done(outputs[cmd[0]]))
    problems = book.check_pdf(tmp_path / "x.pdf", book.TRIMS["17x24"])
    assert any(p.startswith("page 2:") for p in problems)
    assert "font not embedded: Foo" in problems and "Type 3 font: Foo" in problems


# ---- printed learning steps (didactic audit of the book, DID-B01 to DID-B11) ----

_LABEL = r"(?:Entry|Recall|Check|Worked|Review) \d+\.\d+"


def test_every_printed_problem_has_one_answer_in_the_booklet(book_text, answers_text):
    """Entry, recall, check, worked and review problems: same labels, one answer each."""
    asked = re.findall(rf"^\*\*({_LABEL})\*\* ", book_text, re.M)
    answered = re.findall(rf"^\*\*({_LABEL})\*\* ", answers_text, re.M)
    assert sorted(asked) == sorted(answered)
    assert len(asked) == len(set(asked))
    for kind in ("Entry", "Recall", "Check", "Worked", "Review"):
        assert any(a.startswith(kind) for a in asked), kind


def test_each_quick_check_cell_is_printed_as_problems(book_text):
    """A quick check after a text segment is a printed problem, not a pointer (DID-B01)."""
    assert "**Quick check:** `gnclab drill" not in book_text
    assert "`gnclab recall " not in book_text and "**Your turn:** `gnclab worked" not in book_text
    cells = sum(len(ids) for m in content.MODULES.values() for les in m.lessons
                for kind, ids in book.practice.page_cells(les.source) if kind == "check")
    assert len(re.findall(r"^\*\*Check \d+\.\d+\*\* ", book_text, re.M)) == cells >= 100


def test_recall_first_uses_the_prerequisites():
    from gnclab.content.prereq import PREREQS
    for module in content.MODULES.values():
        cp = book.practice.chapter(module.id)
        for lesson in module.lessons:
            got = [it.concept for it in cp.recall.get(lesson.id, [])]
            assert got == list(PREREQS.get(lesson.id, ())), lesson.id


def test_printed_problems_are_deterministic_and_differ_from_the_exercises():
    module = content.MODULES["m01"]
    book.practice.chapter.cache_clear()
    a = [(it.label, it.problem.prompt) for it in book.practice.chapter("m01").order["m01.L1"]
         if isinstance(it, book.practice.Item)]
    book.practice.chapter.cache_clear()
    b = [(it.label, it.problem.prompt) for it in book.practice.chapter("m01").order["m01.L1"]
         if isinstance(it, book.practice.Item)]
    assert a == b
    exercise_prompts = {e.problem.prompt for e in book.exercises(module)}
    assert not exercise_prompts & {p for _, p in a}


def test_fading_rounds_leave_the_last_steps_blank(book_text):
    """Worked example, then round 1 (last step yours), round 2 (last two) (DID-B03)."""
    from gnclab import worked
    for lesson_id in worked.lessons():
        module = content.module(lesson_id.split(".")[0])
        rounds = book.practice.chapter(module.id).fading[lesson_id]
        assert [len(r.hidden) for r in rounds] == [1, 2]
        for r in rounds:
            assert f"**{r.label}** *(your turn {r.round_no} of 2" in book_text
            for k in r.hidden:
                assert r.example.steps[k].text not in book_text   # the answer stays hidden
                assert r.example.steps[k].ask in book_text


def test_mixed_review_is_spaced_and_interleaved():
    """Each chapter reviews itself and 1, 2, 4 and 8 chapters back, mixed (DID-B04)."""
    mods = list(content.MODULES.values())
    for pos, module in enumerate(mods):
        items = book.practice.chapter(module.id).review
        chapters = [it.concept.split(".")[0] for it in items]
        assert module.id in chapters
        for back in book.practice.REVIEW_BACK:
            if pos - back >= 0:
                assert mods[pos - back].id in chapters, (module.id, back)
        if pos >= 1:
            same = sum(a == b for a, b in zip(chapters, chapters[1:]))
            assert same <= len(chapters) // 3, (module.id, chapters)


def test_every_goal_names_its_practice_or_its_test(book_text):
    """Goal box: where each goal is practised, or that the exam tests it (DID-B06)."""
    assert "**Learning goals.** After this section you can:" in book_text
    assert "**After this lesson you can:**" not in book_text
    for module in content.MODULES.values():
        for lesson in module.lessons:
            notes = book.goal_practice(module, lesson.id)
            assert set(notes) <= set(range(1, len(lesson.objectives) + 1))
    assert "*(practice: Checks 1.1–1.2; Exercises 1.1–1.3; programming exercise)*" in book_text


def test_booklet_answers_give_a_reason_and_a_next_step(answers_text):
    """Feedback: value, why, next step; errors are a normal step (DID-B05)."""
    blocks = re.findall(r"^::: exercise\n(.*?)^:::$", answers_text, re.M | re.S)
    assert blocks and all("*Why:*" in b and "*Next:*" in b for b in blocks)
    assert "re-read Section 1.1, “Elementary rotations”" in answers_text
    assert "A wrong answer is a normal step of learning" in answers_text
    for word in ("well done", "great job", "talent", "smart", "your rank", "points:"):
        assert word not in answers_text.lower()


def test_book_says_why_and_has_a_learning_record(indexed_text, book_text):
    from gnclab import why
    assert "## Why this book makes you recall, wait and mix" in book_text
    assert book.md_escape(why.POINTS[0]) in book_text
    assert "# Learning record" in book_text and "\\begin{longtable}" in book_text
    assert "learning record at the end of the book" in book_text
    for lesson_id in ("m01.L1", "m10.L4"):
        assert f"`gnclab reflect {lesson_id}`" not in book_text
    assert "Type your answers, then compare with the key points" not in book_text
    assert "## Entry test (optional) {.unnumbered}" in book_text
    assert book_text.count("\n## Mixed review\n") == len(content.MODULES)


def test_num_ranges():
    assert book._num_ranges(["1.3", "1.4", "1.5", "1.9"]) == "1.3–1.5, 1.9"
    assert book._num_ranges(["2.1"]) == "2.1"
