"""Lectures that follow a script file: the script, the scene code and the narration pack fit together.

No rendering, no manim and no voice model: the scene files are only parsed."""

import ast
import json
import subprocess

import pytest

from gnclab import narration
from gnclab.lecture_script import Block, load_script
from gnclab.paths import repo_root

SCRIPTS = sorted((repo_root() / "lectures").glob("m[0-9][0-9]/L*.script.md"))
ids = [f"{p.parent.name}.{p.name.split('_')[0]}" for p in SCRIPTS]
DRAFTS = sorted((repo_root() / "lectures" / "drafts").glob("*.script.md"))     # scripts without scenes yet
all_ids = ids + [p.name.split("_")[0] + " draft" for p in DRAFTS]


def _scene_methods(py):
    cls = next(n for n in ast.parse(py.read_text(encoding="utf-8")).body
               if isinstance(n, ast.ClassDef) and n.name == "Lecture")
    return {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)}


def _helpers(methods):
    """Scene methods that wait for a phrase that the caller gives: {name: place of the phrase in the call}."""
    out = {}
    for name, m in methods.items():
        params = [a.arg for a in m.args.args[1:]]
        for c in ast.walk(m):
            if (isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute) and c.func.attr in ("at", "go")
                    and c.args and getattr(c.args[0], "id", "") in params):
                out[name] = params.index(c.args[0].id), c.args[0].id
    return out


def _in_loops(method):
    """The phrases of ``for phrase, ... in ((...), ...): t.at(phrase, ...)``."""
    for loop in ast.walk(method):
        if not isinstance(loop, ast.For):
            continue
        used = {getattr(c.args[0], "id", "") for c in ast.walk(loop) if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute)
                and c.func.attr in ("at", "go") and c.args}
        items = loop.iter.args[0] if isinstance(loop.iter, ast.Call) and getattr(loop.iter.func, "id", "") == "enumerate" else loop.iter
        target = loop.target.elts[-1] if items is not loop.iter and isinstance(loop.target, ast.Tuple) else loop.target
        for x in getattr(items, "elts", []):
            pairs = zip(target.elts, x.elts) if isinstance(target, ast.Tuple) and hasattr(x, "elts") else [(target, x)]
            for name, value in pairs:
                if getattr(name, "id", None) in used and isinstance(value, ast.Constant) and isinstance(value.value, str):
                    yield value.value, 1, value.lineno


def _cues(method, helpers):
    """(phrase, nth, line) of every t.at("..."), t.go("..."), self.rows(...) and self.lines(...) with a literal phrase,
    also through a helper method or a loop."""
    yield from _in_loops(method)
    for c in ast.walk(method):
        if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute) and c.func.attr in helpers:
            k, name = helpers[c.func.attr]
            phrase = c.args[k] if k < len(c.args) else next((x.value for x in c.keywords if x.arg == name), None)
            if isinstance(phrase, ast.Constant) and isinstance(phrase.value, str):
                yield phrase.value, 1, c.lineno
        if (isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute) and c.func.attr in ("at", "go")
                and c.args and isinstance(c.args[0], ast.Constant) and isinstance(c.args[0].value, str)):
            nth = next((k.value.value for k in c.keywords if k.arg == "nth" and isinstance(k.value, ast.Constant)), 1)
            yield c.args[0].value, nth, c.lineno
        # self.rows(t, [("cue", words, colour), ...]): one cue per line of text
        if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute) and c.func.attr in ("rows", "lines") and len(c.args) > 1:
            for x in getattr(c.args[1], "elts", []):
                if getattr(x, "elts", None) and isinstance(x.elts[0], ast.Constant):
                    yield x.elts[0].value, 1, x.lineno


@pytest.mark.parametrize("path", SCRIPTS, ids=ids)
def test_every_passage_has_a_scene_and_every_cue_is_spoken(path):
    script = load_script(path)
    assert script.lecture_id == f"{path.parent.name}.{path.name.split('_')[0]}"
    methods = _scene_methods(path.with_name(path.name.replace(".script.md", ".py")))
    missing, unspoken, helpers = [], [], _helpers(methods)
    for b in script.blocks:
        m = methods.get("p_" + b.id.replace(".", "_"))
        if m is None:
            missing.append(b.id)
            continue
        words = [narration.norm(w) for w in b.text.split()]
        for phrase, nth, line in _cues(m, helpers):
            want = [narration.norm(w) for w in phrase.split()]
            if sum(words[i:i + len(want)] == want for i in range(len(words))) < nth:
                unspoken.append((b.id, line, phrase))
    assert not missing, f"passages without a scene method: {missing}"
    assert not unspoken, f"cue phrases that the script does not say: {unspoken}"


def _leads(path):
    """The passage ids with a key phrase (the class attribute LEADS)."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "LEADS":
            return {k.value for k in n.value.keys}
    return set()


@pytest.mark.parametrize("path", SCRIPTS, ids=ids)
def test_no_long_narration_over_an_empty_screen(path):
    """A passage that clears the screen shows its first picture within 18 words (about 7 s), or a key phrase."""
    scene = path.with_name(path.name.replace(".script.md", ".py"))
    methods, leads, late = _scene_methods(scene), _leads(scene), []
    helpers = _helpers(methods)
    for b in load_script(path).blocks:
        m = methods["p_" + b.id.replace(".", "_")]
        first = next((c for c in ast.walk(m) if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute)
                      and c.func.attr in ("show", "do")), None)
        if first is None or first.func.attr != "show" or b.id in leads:
            continue
        if not (first.args and isinstance(first.args[0], ast.List) and not first.args[0].elts):
            continue
        calls = [c for c in ast.walk(m) if isinstance(c, ast.Call)]
        if any(getattr(c.func, "attr", "") == "do" for c in calls) or any(      # a loop over cues: not checked here
                getattr(c.func, "attr", "") == "at" and not isinstance(c.args[0], ast.Constant) for c in calls):
            continue
        words = [narration.norm(w) for w in b.text.split()]
        at = []
        for phrase, _, _ in _cues(m, helpers):
            want = [narration.norm(w) for w in phrase.split()]
            at += [i for i in range(len(words)) if words[i:i + len(want)] == want][:1]
        if at and min(at) > 18:
            late.append((b.id, min(at)))
    assert not late, f"(passage, words before the first picture): {late}; add a key phrase to LEADS"


@pytest.mark.parametrize("path", SCRIPTS + DRAFTS, ids=all_ids)
def test_script_is_a_full_lesson(path):
    """The owner's standard: long enough to explain, context first, a goal, questions, a summary."""
    script = load_script(path)
    words = sum(len(b.text.split()) for b in script.blocks)
    assert words > 3000, f"only {words} words (about {words // 140} minutes)"
    assert script.chapters[0].id == "open" and script.chapters[-1].id == "recap"
    assert script.chapters[0].blocks[-1].tone == "key"          # the goals close the opening
    assert sum(b.tone == "question" for b in script.blocks) >= 4
    for c in script.chapters[1:-1]:
        assert c.blocks[-1].tone in ("key", "plain"), f"chapter {c.id} has no closing summary"


@pytest.mark.parametrize("path", SCRIPTS + DRAFTS, ids=all_ids)
def test_script_is_plain_speech(path):
    """The narration is spoken: words instead of digits and symbols, no notes in brackets."""
    bad = [(b.id, w) for b in load_script(path).blocks for w in b.text.split()
           if any(c.isdigit() for c in w.replace("atan2", "")) or any(c in "()[]{}=+*/°–—_;:" for c in w)]
    assert not bad


@pytest.mark.parametrize("path", SCRIPTS, ids=ids)
def test_claims_table_lists_every_source_of_the_script(path):
    table = path.with_name(path.name.replace(".script.md", ".sources.md")).read_text(encoding="utf-8")
    missing = [b.id for b in load_script(path).blocks if b.cite and f"| {b.id} |" not in table]
    assert not missing
    assert all(b.cite in table for b in load_script(path).blocks if b.cite)


def test_script_format_errors_name_the_line(tmp_path):
    f = tmp_path / "x.script.md"
    f.write_text("# m01.L1 T\n## a | A\n[a.1 | loud | -]\ntext\n", encoding="utf-8")
    with pytest.raises(ValueError, match=":3: unknown tone loud"):
        load_script(f)
    f.write_text("# m01.L1 T\n## a | A\n[b.1 | normal | -]\ntext\n", encoding="utf-8")
    with pytest.raises(ValueError, match="id of another chapter"):
        load_script(f)
    f.write_text("# m01.L1 T\n## a | A\n[a.1 | normal | -]\n", encoding="utf-8")
    with pytest.raises(ValueError, match="without text"):
        load_script(f)


def test_word_times_follow_the_recogniser_and_fill_gaps():
    words = "Take the angle a and the matrix.".split()
    heard = [("Take", .1, .3), ("the", .3, .4), ("angle", .4, .8), ("eh", .8, 1.), ("and", 1., 1.2),
             ("the", 1.2, 1.3), ("matrix.", 1.3, 1.9)]
    t = narration.align(words, heard, 2.0)
    assert len(t) == len(words)
    assert t[2] == (.4, .8) and t[-1] == (1.3, 1.9)
    assert .8 <= t[3][0] <= t[3][1] <= 1.0                      # "a" was heard as "eh"
    assert all(x[0] <= x[1] <= y[0] + 1e-9 for x, y in zip(t, t[1:]))


def _passage(text, words, said=None):
    return narration.Passage(Block("a.1", "normal", None, text), None, 9.0, 0, 0, words, said or text, "draft")


def test_cue_time_of_a_phrase():
    text = "One axis moves. The other axis stays."
    p = _passage(text, narration.draft_words(text)[0])
    assert p.when("axis") < p.when("axis", nth=2)
    assert p.when("other axis", end=True) == p.words[5][1]
    with pytest.raises(KeyError):
        p.when("no such words")


def test_subtitles_keep_every_word_in_order():
    text = ("This is a longer sentence, with a comma in the middle, that needs more than one subtitle to be read "
            "in peace. Then a short one.")
    cues = _passage(text, narration.draft_words(text)[0]).subtitles()
    assert " ".join(c[2] for c in cues) == text
    assert all(len(c[2]) <= 90 for c in cues)
    assert all(a[1] <= b[0] + 1e-9 for a, b in zip(cues, cues[1:]))


def test_changed_text_needs_new_audio(tmp_path, monkeypatch):
    f = tmp_path / "L1.script.md"
    f.write_text("# m01.L1 T\n## a | A\n[a.1 | normal | -]\nfirst text\n[a.2 | normal | -]\nsecond text\n",
                 encoding="utf-8")
    d = tmp_path / "m01" / "L1"
    d.mkdir(parents=True)
    e = {"file": "a.1.ogg", "source": "copy", "said": "x", "words": [[0, 1], [1, 2]], "seconds": 2}
    (d / "narration.json").write_text(json.dumps({"blocks": {
        "a.1": {**e, "sha": narration.text_sha("first  text")}, "a.2": {**e, "sha": narration.text_sha("old text")}}}))
    monkeypatch.setenv("GNCLAB_VOICE_DIR", str(tmp_path))
    n = narration.Narration(load_script(f), draft=False)
    assert n.missing() == ["a.2"]
    with pytest.raises(RuntimeError, match="no audio for this text"):
        n.passage("a.2")


def test_no_voice_data_in_the_repository():
    """Recordings and the voice file of the narrator are personal data."""
    r = subprocess.run(["git", "ls-files"], cwd=repo_root(), capture_output=True, text=True)
    if r.returncode:
        pytest.skip("not a git checkout")
    bad = (".npz", ".wav", ".mp3", ".ogg", ".opus", ".webm", ".m4a", ".flac")
    assert not [f for f in r.stdout.splitlines() if f.lower().endswith(bad)]
