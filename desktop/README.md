# gnclab desktop app

A download-and-run app for the course on Windows and Linux. Inside
it: a standalone Python with gnclab and every dependency, JupyterLab, the
zig C compiler (Module 10), and the course files of its version. The
learner needs no terminal, no Python install and no git.

## What it does at each start

1. Installs or updates the course folder (default `Documents/gnclab`)
   with `python -m gnclab.course sync` (see `gnclab/course.py`). Course
   files are replaced; the learner's files (`workspace/`, `notebooks/`,
   `progress/`, `projects/mXX/`) are never touched.
2. Starts `gnclab app` (JupyterLab with the home screen, `gnclab/app/`)
   on `127.0.0.1`, on a free port, with a new random token.
3. Shows the home screen in its window. JupyterLab opens in the same
   window (tab "JupyterLab").

When the window closes, the app asks Jupyter to shut down (kernels and
terminals stop), then stops the server.

The app also writes small `gnclab` launchers (`gnclab.cmd` on Windows) to
`<course folder>/.gnclab/bin` and puts that folder first on `PATH` for the
server, so terminals in the app run `gnclab ...` with the app's Python.
The module exam (`gnclab exam`, the "Take the exam" button) runs in such a
terminal, offline. Claude Code, if you use its optional extras, uses the
same launcher (see `CLAUDE.md`).

Logs: the app's log folder (`server.log`, `course-sync.log`), for example
`~/.local/share/io.github.gnclab.desktop/logs` on Linux.

## Files

| File | What it is |
| --- | --- |
| `src-tauri/` | The Tauri 2 shell (Rust): `src/main.rs`, `tauri.conf.json`, icons |
| `ui/` | The start page that shows progress while the server starts |
| `build_bundle.py` | Builds `src-tauri/resources/` (Python + course files) for this system |
| `smoke_bundle.py` | Tests the app's Python: course install, Module 1 and 10 graders |
| `icon.svg` | The ADCS Academy icon (a copy of `site/icons/icon.svg` from gnclab-lectures) |
| `make_icons.py` | Draws every app icon (`src-tauri/icons/`, `ui/icon.png`) from `icon.svg` |
| `src-tauri/nsis/hooks.nsh` | Windows installer hook: Explorer drops its cached icons after an update |

## Build it yourself

You need Rust, Node.js, Python 3.11+ and `uv` (`pip install uv`). On
Linux also the WebKitGTK packages (see `.github/workflows/desktop.yml`).
From the repository root:

```bash
python desktop/build_bundle.py
cd desktop
npx @tauri-apps/cli@2.13.1 build --config "{\"version\": \"$(python build_bundle.py --version)\"}"
```

The installer is in `desktop/src-tauri/target/release/bundle/`.
CI (`.github/workflows/desktop.yml`) builds and tests it on every pull
request that changes the app or the tool, and keeps the installers as
artifacts for 14 days.

Smoke mode: with `GNCLAB_DESKTOP_SMOKE=<file>` the app writes a report to
that file once the home screen has loaded, then quits.
`GNCLAB_DESKTOP_COURSE_DIR` chooses another course folder.

## Not signed

The installers are not code-signed. Windows SmartScreen warns about an
unknown developer the first time.

There is no macOS installer: no intended user of the course has a Mac.
