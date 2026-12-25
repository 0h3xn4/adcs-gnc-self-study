"""Build the recording page (teleprompter + recorder) from lecture script files.

    python lectures/pipeline/recorder/build.py OUT.html lectures/m01/L1_frames_and_dcms.script.md [...]

The page is published as a private claude.ai page. The reader records passage
by passage and sends the saved zip back. The recording is the model for the
narrator voice (sound, pronunciation, pauses); it is never used raw in a video,
and it never goes into a public repository.

terms.script.md (words that recur in the course) is added as the second chapter
of the first lecture, so that "Opening" plus "Words and formulas" make one
session of about six minutes.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from gnclab.lecture_script import load_script  # noqa: E402

SAY = ('Symbols: "A B N" is three separate letters. "atan2" is "a tan two". "phi" rhymes with "fly". '
       '"Euler" sounds like "oiler". "DCM" and "WMAP" are "D C M" and "W map".')


def main(out, files):
    lectures = []
    for f in files:
        s = load_script(f)
        lectures.append({"id": s.lecture_id, "title": f"{s.lecture_id} {s.title}", "chapters": [
            {"id": c.id, "title": "Opening" if c is s.chapters[0] else c.title,
             "passages": [{"id": b.id, "tone": b.tone, "text": b.text} for b in c.blocks]} for c in s.chapters]})
    terms = load_script(Path(__file__).with_name("terms.script.md")).chapters[0]
    lectures[0]["chapters"].insert(1, {"id": terms.id, "title": terms.title, "passages": [
        {"id": b.id, "tone": b.tone, "text": b.text} for b in terms.blocks]})
    data = json.dumps({"lectures": lectures, "say": SAY}, ensure_ascii=False).replace("<", "\\u003c")
    page = Path(__file__).with_name("recorder.html").read_text(encoding="utf-8")
    assert page.count("/*DATA*/null") == 1
    Path(out).write_text(page.replace("/*DATA*/null", data), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
