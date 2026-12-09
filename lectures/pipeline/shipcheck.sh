#!/bin/bash
# Safety check of a ship branch before it is pushed and merged.
# Usage (inside the ship worktree): lectures/pipeline/shipcheck.sh [base, default origin/main]
# Fails (exit 1) when the diff against the base:
#  - touches a path outside the allowed lecture paths (CI, CLAUDE.md, .claude/, progress/, workspace/,
#    projects/, graders/, transfer/, media/ ... need a separate, reviewed PR),
#  - adds a file over 2 MB, or a video, audio or PDF file,
#  - adds text that looks like a secret (tokens, private keys) or an e-mail address other than
#    noreply addresses (the learner's address must never be in the repo),
#  - adds an absolute scratchpad path to a lesson.
set -uo pipefail
BASE=${1:-origin/main}
fail=0
say() { echo "SHIPCHECK: $*"; fail=1; }

ALLOWED='^(lectures/m[0-9]{2}/L[0-9]_[a-z0-9_]+\.(py|sources\.md|verification\.md)|lectures/pipeline/[A-Za-z0-9_./-]+|lessons/m[0-9]{2}/L[0-9]_[a-z0-9_]+\.(md|ipynb)|gnclab/lecture_anim\.py|gnclab/audio_audit\.py|tests/test_lectures\.py|CHANGELOG\.md|pyproject\.toml|gnclab/__init__\.py|HANDOFF\.md|\.gitignore)$'
while IFS=$'\t' read -r st path; do
  [[ "$path" =~ $ALLOWED ]] || say "path not allowed in a lecture PR: $st $path"
done < <(git diff --name-status "$BASE"...HEAD | awk -F'\t' '{print $1"\t"$NF}')

while read -r path; do
  [ -f "$path" ] || continue
  sz=$(stat -c %s "$path")
  [ "$sz" -gt 2097152 ] && say "file over 2 MB: $path ($sz bytes)"
  case "$path" in *.mp4|*.wav|*.mp3|*.pdf|*.mkv|*.webm) say "media or PDF file: $path";; esac
done < <(git diff --name-only --diff-filter=AM "$BASE"...HEAD)

ADDED=$(git diff "$BASE"...HEAD --unified=0 --no-color | grep -E '^\+' | grep -vE '^\+\+\+ ')
echo "$ADDED" | grep -nE '(ghp_|gho_|ghs_|github_pat_)[A-Za-z0-9_]{20,}|sk-ant-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[abp]-[A-Za-z0-9-]{10,}' \
  && say "possible secret in the added lines (above)"
EMAILS=$(echo "$ADDED" | grep -oiE '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}' | grep -viE '^(noreply@anthropic\.com|[0-9]+\+[A-Za-z0-9-]+@users\.noreply\.github\.com)$' | sort -u)
for e in $EMAILS; do say "e-mail address in added lines: $e"; done
git diff "$BASE"...HEAD --unified=0 --no-color -- 'lessons/*' | grep -E '^\+.*/tmp/claude-0/' && say "scratchpad path in a lesson"

if [ $fail -eq 0 ]; then echo "SHIPCHECK: OK ($(git diff --name-only "$BASE"...HEAD | wc -l) files)"; fi
exit $fail
