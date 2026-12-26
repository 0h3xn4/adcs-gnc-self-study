#!/bin/bash
# Set up a fresh cloud container for the lecture pipeline (about 15-25 min).
# Usage: lectures/pipeline/setup_container.sh <scratchpad dir>
# Needs: this repository, and the private repo gnclab-sources cloned at
# /home/user/gnclab-sources (books, for source checks only; never commit them).
# Idempotent: every step skips work that is already done.
set -euo pipefail
SC=${1:?usage: setup_container.sh <scratchpad dir>}
REPO=$(cd "$(dirname "$0")/../.." && pwd)
P=$REPO/lectures/pipeline
B=$REPO/lectures/build
export HF_HUB_DISABLE_XET=1
mkdir -p "$SC"/{src,audio_audit,resp,locks,lectures_v4,prog_agents} "$B"

echo "== 1. system packages"
if ! command -v dvisvgm >/dev/null || ! command -v pdftoppm >/dev/null; then
  apt-get update -qq
  apt-get install -y -qq texlive-latex-base texlive-latex-extra texlive-fonts-recommended \
    texlive-science dvisvgm fonts-inter libcairo2-dev libpango1.0-dev pkg-config poppler-utils ffmpeg >/dev/null
fi

echo "== 2. Python environment for rendering (pinned to the versions of the first renders)"
V=/home/user/.venv-gnclab
[ -x $V/bin/python ] || python3 -m venv $V
$V/bin/pip install -q -c "$P/constraints-lectures.txt" -e "$REPO[lectures]"
$V/bin/pip install -q -c "$P/constraints-lectures.txt" --only-binary=:all: "av>=15,<19"

echo "== 3. Phonon voice (ptts + model files, checked by sha256)"
[ -x "$B/venv-phonon/bin/python" ] || python3 -m venv "$B/venv-phonon"
"$B/venv-phonon/bin/pip" install -q -r "$P/constraints-phonon.txt"
M=$B/phonon-models/phonon; mkdir -p "$M" "$B/phonon-models/phonon-voices/voices"
HF=https://huggingface.co
REV=0a1604157a6c659480e779361a61f809451d0d49   # gradium/phonon-31m-en; weights verified identical to the first renders
for f in LICENSE chat_template.jinja config.json default-voice.safetensors generation_config.json \
         model.q8.gguf model.safetensors processor_config.json tokenizer.5.0.0.json tokenizer.json \
         tokenizer.model tokenizer_config.json; do
  [ -s "$M/$f" ] || curl -sSfL -o "$M/$f" "$HF/gradium/phonon-31m-en/resolve/$REV/$f"
done
(cd "$M" && sha256sum -c --quiet "$P/phonon-model.sha256")
VREV=0ee17205f254b5abc43b266c8a0f215565c352f7  # gradium/phonon-voices
VD=$B/phonon-models/phonon-voices
[ -s "$VD/voices.jsonl" ] || curl -sSfL -o "$VD/voices.jsonl" "$HF/gradium/phonon-voices/resolve/$VREV/voices.jsonl"
python3 -c "import json,sys;[print(json.loads(l)['filename']) for l in open(sys.argv[1]) if l.strip()]" "$VD/voices.jsonl" |
while read -r f; do [ -s "$VD/$f" ] || curl -sSfL -o "$VD/$f" "$HF/gradium/phonon-voices/resolve/$VREV/$f"; done

echo "== 4. Whisper small.en (audio checks)"
$V/bin/python -c "from faster_whisper import WhisperModel; WhisperModel('small.en', device='cpu', compute_type='int8', download_root='$B/whisper')" >/dev/null

echo "== 5. Book search tools (private books -> page text, page map)"
G=/home/user/gnclab-sources
S=$SC/src
cp "$P"/source-tools/* "$S/"
chmod +x "$S/srcgrep" "$S/pageimg"
if [ -f "$G/Fundamentals_of_attitude_determination_and_control.pdf" ]; then
  mkdir -p "$S/mc" "$S/vallado" "$S/open"
  [ -s "$S/mc/full.txt" ] || pdftotext -layout "$G/Fundamentals_of_attitude_determination_and_control.pdf" "$S/mc/full.txt"
  [ -s "$S/vallado/full.txt" ] || pdftotext -layout "$G/Fundamentals_of_Astrodynamics_and_Applications.pdf" "$S/vallado/full.txt"
  if [ ! -s "$S/mc/map.json" ] || [ ! -s "$S/vallado/map.json" ]; then
    (cd "$S" && python3 index.py && python3 fixprinted.py)
  fi
else
  echo "WARNING: $G is missing: clone gnclab-sources there, then run this script again" >&2
fi

echo "== 6. Pipeline texts and helpers in the scratchpad"
for f in LECTURE_BRIEF.md WRITER_PROMPT.md VERIFIER_PROMPT.md CONTINUE_NOTE.md; do
  sed -E "s#/tmp/claude-0/(s/[0-9]+|-home-user/[0-9a-f-]+)/scratchpad#$SC#g" "$P/$f" > "$SC/$f"
done
cp "$P/vcollect.py" "$SC/audio_audit/vcollect.py"
cp "$P/renderslot.sh" "$SC/renderslot.sh" && chmod +x "$SC/renderslot.sh"
cp "$P/clipchk.py" "$P/respell_test.py" "$SC/resp/"

echo "== 7. Smoke test"
cd "$REPO"
GNCLAB_PROGRESS_DIR=$SC/prog_agents $V/bin/python -c "import manim, faster_whisper, gnclab.lecture_anim as la; print('manim', manim.__version__, '| phonon_text:', la.phonon_text('The cosine of A B N.'))"
echo "setup done. GNCLAB_SC=$SC"
