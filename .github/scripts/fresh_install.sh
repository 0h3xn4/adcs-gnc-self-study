#!/usr/bin/env bash
# Fresh install, the way a new colleague does it: docs/getting-started.md
# steps 3 and 4 (the same commands as the README "Start" section).
#
# Run it from the root of a fresh clone. PYTHON selects the interpreter
# (default: python3). If you change the install steps in the docs, change
# them here too: .github/workflows/fresh-install.yml runs this script on
# Linux, macOS and WSL 2.
#
# The workspace is the unsolved stub, so `gnclab check` must run and report
# zero passed checks. The script never writes solution code.
set -euo pipefail

PY="${PYTHON:-python3}"
fail() { echo "FRESH-INSTALL FAILED: $*" >&2; exit 1; }

echo "== Interpreter: $(command -v "$PY") ($("$PY" --version 2>&1))"
echo "== System: $(uname -srm)"

echo "== Step 3: install"
"$PY" -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate
pip install -e . -c constraints.txt
gnclab --version
gnclab lessons
[ -f notebooks/m01/L1_frames_and_dcms.ipynb ] || fail "gnclab lessons built no m01.L1 notebook"

echo "== Step 4: first lesson"
gnclab next | tee next.out
grep -q "m01.L1" next.out || fail "gnclab next does not point to m01.L1"

rc=0
gnclab check m01.L1 > check.out 2>&1 || rc=$?
cat check.out
[ "$rc" -eq 1 ] || fail "gnclab check m01.L1 exited $rc (expected 1: the stub passes no check)"
grep -Eq "^m01\.L1: 0/[0-9]+ checks passed" check.out || fail "no check summary for m01.L1"
[ -f progress/state.json ] || fail "gnclab check wrote no progress/state.json"

echo "== The lesson notebook runs in a Jupyter kernel"
jupyter nbconvert --to notebook --execute --ExecutePreprocessor.timeout=300 \
  --output-dir "$(mktemp -d)" notebooks/m01/L1_frames_and_dcms.ipynb

echo "== jupyter lab starts and serves"
jupyter lab --no-browser --port 8899 --IdentityProvider.token=fresh > jlab.out 2>&1 &
jpid=$!
ok=""
for _ in $(seq 1 60); do
  if python -c 'import urllib.request as u; u.urlopen("http://localhost:8899/api/status?token=fresh", timeout=5)' 2>/dev/null; then
    ok=1; break
  fi
  sleep 2
done
kill "$jpid" 2>/dev/null || true
[ -n "$ok" ] || { cat jlab.out; fail "jupyter lab did not serve within 120 s"; }

echo "== Module 10: the C toolchain is found"
rc=0
gnclab check m10.L3 > check10.out 2>&1 || rc=$?
cat check10.out
[ "$rc" -eq 1 ] || fail "gnclab check m10.L3 exited $rc (expected 1: the stub passes no check)"
grep -Eq "^m10\.L3: 0/[0-9]+ checks passed" check10.out || fail "no check summary for m10.L3"
# "not implemented yet" comes from calling the compiled stub, so gcc built it.
grep -q "gnc_quat_mult() is not implemented yet" check10.out || fail "m10.L3 did not build the C stub with gcc"

rm -f next.out check.out check10.out jlab.out
echo "FRESH-INSTALL OK"
