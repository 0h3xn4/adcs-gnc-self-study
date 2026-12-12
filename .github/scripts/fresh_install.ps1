# Fresh install on native Windows, the way a new colleague does it:
# docs/getting-started.md steps 3 and 4, in PowerShell (the same commands
# as fresh_install.sh on Linux, macOS and WSL).
#
# Run it from the root of a fresh clone. $env:PYTHON selects the
# interpreter (default: python). The computer has no gcc: Module 10 uses
# zig cc from the ziglang package, which pip installs with gnclab.
#
# The workspace is the unsolved stub, so `gnclab check` must run and report
# zero passed checks. The script never writes solution code.
$ErrorActionPreference = 'Stop'
$PY = if ($env:PYTHON) { $env:PYTHON } else { 'python' }
function Fail($msg) { Write-Error "FRESH-INSTALL FAILED: $msg"; exit 1 }
function Check($what) {
  # Stops when the native command before it failed.
  if ($LASTEXITCODE -ne 0) { Fail "$what exited $LASTEXITCODE" }
}

Write-Host "== Interpreter: $((Get-Command $PY).Source) ($(& $PY --version 2>&1))"
Write-Host "== System: $([System.Environment]::OSVersion.VersionString)"
if (Get-Command gcc -ErrorAction SilentlyContinue) { Fail "gcc is on PATH: the test must run without it" }

Write-Host "== Step 3: install"
& $PY -m venv .venv; Check 'python -m venv'
. .\.venv\Scripts\Activate.ps1
python -m pip install -e . -c constraints.txt; Check 'pip install'
gnclab --version; Check 'gnclab --version'
gnclab lessons; Check 'gnclab lessons'
if (-not (Test-Path notebooks\m01\L1_frames_and_dcms.ipynb)) { Fail "gnclab lessons built no m01.L1 notebook" }

Write-Host "== Step 4: first lesson"
$next = gnclab next | Out-String
Write-Host $next
if ($next -notmatch 'm01\.L1') { Fail "gnclab next does not point to m01.L1" }

$check = gnclab check m01.L1 2>&1 | Out-String
$rc = $LASTEXITCODE
Write-Host $check
if ($rc -ne 1) { Fail "gnclab check m01.L1 exited $rc (expected 1: the stub passes no check)" }
if ($check -notmatch '(?m)^m01\.L1: 0/[0-9]+ checks passed') { Fail "no check summary for m01.L1" }
if (-not (Test-Path progress\state.json)) { Fail "gnclab check wrote no progress\state.json" }

Write-Host "== The lesson notebook runs in a Jupyter kernel"
$out = Join-Path ([System.IO.Path]::GetTempPath()) ("nb-" + [guid]::NewGuid())
jupyter nbconvert --to notebook --execute --ExecutePreprocessor.timeout=300 --output-dir $out notebooks\m01\L1_frames_and_dcms.ipynb; Check 'jupyter nbconvert'

Write-Host "== jupyter lab starts and serves"
$jl = Start-Process -FilePath jupyter -ArgumentList 'lab', '--no-browser', '--port', '8899', '--IdentityProvider.token=fresh' -PassThru -NoNewWindow -RedirectStandardError jlab.err
$ok = $false
for ($i = 0; $i -lt 60; $i++) {
  try { Invoke-WebRequest -UseBasicParsing -TimeoutSec 5 'http://localhost:8899/api/status?token=fresh' | Out-Null; $ok = $true; break } catch { Start-Sleep 2 }
}
taskkill /T /F /PID $jl.Id | Out-Null  # jupyter.exe and its Python child
if (-not $ok) { Get-Content jlab.err; Fail "jupyter lab did not serve within 120 s" }

Write-Host "== Module 10: the C toolchain (zig cc) is found"
$check10 = gnclab check m10.L3 2>&1 | Out-String
$rc = $LASTEXITCODE
Write-Host $check10
if ($rc -ne 1) { Fail "gnclab check m10.L3 exited $rc (expected 1: the stub passes no check)" }
if ($check10 -notmatch '(?m)^m10\.L3: 0/[0-9]+ checks passed') { Fail "no check summary for m10.L3" }
# "not implemented yet" comes from calling the compiled stub, so the compiler built it.
if ($check10 -notmatch 'gnc_quat_mult\(\) is not implemented yet') { Fail "m10.L3 did not build the C stub" }

Remove-Item -ErrorAction SilentlyContinue jlab.err
Write-Host "FRESH-INSTALL OK"
# The last gnclab check exited 1 on purpose; the script itself succeeded.
exit 0
