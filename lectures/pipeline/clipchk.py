"""Listen-check narration blocks of a rendered lecture.

Usage: python clipchk.py mNN/LN@<seconds> [...]
Cuts the say block nearest to <seconds> from <SC>/lectures_v4/mNN/LN.mp4,
transcribes it with faster-whisper small.en and prints the written text, the
text as sent to the voice (respellings applied) and what was heard.
<SC> is $GNCLAB_SC, or the folder above this script's folder.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path("/home/user/adcs-gnc-self-study")
sys.path.insert(0, str(REPO))
from gnclab.lecture_anim import phonon_text  # noqa: E402
from faster_whisper import WhisperModel  # noqa: E402

SC = Path(os.environ.get("GNCLAB_SC", Path(__file__).resolve().parent.parent))
V = SC / "lectures_v4"
WAV = SC / "resp" / "c.wav"
m = WhisperModel("small.en", device="cpu", compute_type="int8", download_root=str(REPO / "lectures/build/whisper"))
for spec in sys.argv[1:]:
    f, t = spec.split("@")
    d = json.load(open(V / f"{f}.json"))
    x = min(d["narration"], key=lambda n: abs(n["start"] - float(t)))
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-ss", str(x["start"]),
                    "-t", str(x["end"] - x["start"]), "-i", str(V / f"{f}.mp4"), "-ac", "1", "-ar", "16000",
                    str(WAV)], check=True)
    s, _ = m.transcribe(str(WAV), beam_size=5)
    print(spec, "\n  TEXT :", x["text"], "\n  PHON :", phonon_text(x["text"]),
          "\n  HEARD:", " ".join(y.text for y in s).strip())
