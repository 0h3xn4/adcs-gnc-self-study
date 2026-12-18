"""The gnclab home screen as a Jupyter server extension, and ``gnclab app``.

``gnclab app`` starts JupyterLab with this extension. The home screen is at
``/gnclab``; JupyterLab (notebooks, workspace files) is at ``/lab`` on the
same server, so one token protects both. The desktop app starts the same
server and shows ``/gnclab`` in its window.

Routes (all need the Jupyter token or login cookie; POST also needs the
XSRF header, as every Jupyter API call does):

- ``GET  /gnclab``                   the home page
- ``GET  /gnclab/static/<file>``     its script, style sheet and vendored xterm.js
- ``GET  /gnclab/api/overview``      progress, next steps (``gnclab.app.api.overview``)
- ``POST /gnclab/api/check``         ``{"lesson": "m01.L1"}``: run ``gnclab check``, return its output
- ``POST /gnclab/api/lessons``       build missing notebooks (``gnclab lessons``)
- ``POST /gnclab/api/cancel``        ``{"job": "check"|"lessons"}``: stop that running command
- ``GET  /gnclab/api/update``        is a newer desktop app out? (``gnclab.app.updates``)
- ``GET  /gnclab/api/lectures[/<id>]`` lecture list, or one lecture's player data;
  ``POST`` ``{"action": "download"|"cancel"|"delete"}`` keeps a video for offline use
  (``gnclab.app.lectures``); ``GET /gnclab/lectures/files/<file>`` serves them
- ``POST /gnclab/api/run``           ``{"cmd": "drill", "arg": "m01.L1"}``: open a Jupyter
  terminal that runs the command; the page connects to it with xterm.js
- ``GET|POST /gnclab/api/prefs``     display preferences such as the zoom (``gnclab.app.prefs``)
"""

from __future__ import annotations

import argparse
import html
import json
import os
import secrets
import signal
import subprocess
import sys
import threading
import sysconfig
from pathlib import Path

STATIC = Path(__file__).with_name("static")
LAB_SETTINGS = Path(__file__).with_name("lab_settings")
CHECK_TIMEOUT = 900  # s; the grader has its own, shorter limit (GNCLAB_CHECK_TIMEOUT)


def _jupyter_server_extension_points():
    return [{"module": "gnclab.app"}]


# Commands that the page waits for (check, lessons). Cancel stops one with all its child
# processes (the grader runs in a child of `gnclab check`).
JOBS = ("check", "lessons")
STOP_GRACE = 3.0  # s between the polite stop and the hard kill
_jobs: dict[str, subprocess.Popen] = {}
_cancelled: set[str] = set()
_jobs_lock = threading.Lock()


def _stop_tree(proc: subprocess.Popen, hard: bool) -> None:
    """Stop `proc` and its children (POSIX: its process group; Windows: taskkill /T)."""
    if proc.poll() is not None:
        return
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", *(["/F"] if hard else [])],
                           capture_output=True, timeout=30)
            if hard:
                proc.kill()
        else:
            os.killpg(proc.pid, signal.SIGKILL if hard else signal.SIGTERM)
    except (OSError, subprocess.SubprocessError):
        pass


def _run_job(cmd: list[str], job: str | None, cwd, env=None) -> tuple[subprocess.CompletedProcess, bool]:
    """Run `cmd` in a new process group; returns the finished process and whether
    `cancel(job)` stopped it. CHECK_TIMEOUT is the longest run."""
    group = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt"
             else {"start_new_session": True})
    proc = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, encoding="utf-8", errors="replace", **group)
    if job:
        with _jobs_lock:
            _jobs[job] = proc
            _cancelled.discard(job)
    try:
        try:
            out, err = proc.communicate(timeout=CHECK_TIMEOUT)
        except subprocess.TimeoutExpired:
            _stop_tree(proc, hard=True)
            out, err = proc.communicate()
    finally:
        with _jobs_lock:
            if job and _jobs.get(job) is proc:
                del _jobs[job]
            cancelled = bool(job) and job in _cancelled
            _cancelled.discard(job)
    return subprocess.CompletedProcess(proc.args, proc.returncode, out, err), cancelled


def _gnclab(*args: str, job: str | None = None) -> tuple[subprocess.CompletedProcess, bool]:
    """Run the gnclab command line in a child process, in the course folder."""
    from gnclab.paths import repo_root
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return _run_job([sys.executable, "-m", "gnclab.cli", *args], job, repo_root(), env)


def cancel(job: str) -> bool:
    """Stop the running `job` (and its children). False if it does not run."""
    with _jobs_lock:
        proc = _jobs.get(job)
        if proc is None or proc.poll() is not None:
            return False
        _cancelled.add(job)
    _stop_tree(proc, hard=False)
    threading.Timer(STOP_GRACE, _stop_tree, args=(proc, True)).start()
    return True


def _handlers(base_url: str):
    import tornado.ioloop
    import tornado.web
    from jupyter_server.base.handlers import APIHandler, JupyterHandler
    from jupyter_server.utils import url_path_join

    from gnclab.app import api

    class HomeHandler(JupyterHandler):
        @tornado.web.authenticated
        def get(self):
            self.xsrf_token  # noqa: B018  (sets the _xsrf cookie that the page sends back)
            page = (STATIC / "index.html").read_text(encoding="utf-8")
            self.set_header("Content-Type", "text/html; charset=utf-8")
            self.set_header("Cache-Control", "no-store")
            static = html.escape(url_path_join(self.base_url, "gnclab", "static"), quote=True)
            self.finish(page.replace("{{BASE_URL}}", json.dumps(self.base_url).replace("<", "\\u003c")).replace("{{STATIC}}", static))

    class OverviewHandler(APIHandler):
        @tornado.web.authenticated
        async def get(self):
            from gnclab.paths import CourseFilesNotFound
            from gnclab.state import StateFileError
            try:
                data = await tornado.ioloop.IOLoop.current().run_in_executor(None, api.overview)
            except (StateFileError, CourseFilesNotFound) as exc:
                # Its text says what happened and what to do (UX-14): the page shows it as it is.
                raise tornado.web.HTTPError(409, str(exc)) from None
            self.finish(json.dumps(data))

    class CheckHandler(APIHandler):
        @tornado.web.authenticated
        async def post(self):
            body = self.get_json_body() or {}
            try:
                args = api.command_args("check", body.get("lesson"))
            except api.BadCommand as exc:
                raise tornado.web.HTTPError(400, str(exc)) from None
            proc, cancelled = await tornado.ioloop.IOLoop.current().run_in_executor(
                None, lambda: _gnclab(*args, job="check"))
            self.finish(json.dumps({"ok": proc.returncode == 0 and not cancelled, "code": proc.returncode,
                                    "cancelled": cancelled, "output": proc.stdout + proc.stderr}))

    class UpdateHandler(APIHandler):
        @tornado.web.authenticated
        async def get(self):
            from gnclab.app import updates
            from gnclab.paths import repo_root
            cache = repo_root() / ".gnclab" / "update-check.json"
            data = await tornado.ioloop.IOLoop.current().run_in_executor(None, updates.check, cache)
            self.finish(json.dumps(data))

    from gnclab.app import lectures

    class LecturesHandler(APIHandler):
        @tornado.web.authenticated
        def get(self):
            self.finish(json.dumps(lectures.listing()))

    class LectureHandler(APIHandler):
        @tornado.web.authenticated
        async def get(self, lecture_id):
            base = url_path_join(self.base_url, "gnclab", "lectures", "files") + "/"
            try:
                data = await tornado.ioloop.IOLoop.current().run_in_executor(
                    None, lectures.details, lecture_id, base)
            except lectures.UnknownLecture as exc:
                raise tornado.web.HTTPError(404, str(exc)) from None
            except Exception as exc:  # offline and nothing cached
                raise tornado.web.HTTPError(502, f"cannot reach the lecture files: {exc}") from None
            self.finish(json.dumps(data))

        @tornado.web.authenticated
        def post(self, lecture_id):
            action = (self.get_json_body() or {}).get("action")
            try:
                if action == "download":
                    self.finish(json.dumps(lectures.start_download(lecture_id)))
                elif action == "cancel":
                    self.finish(json.dumps({"cancelled": lectures.cancel_download(lecture_id)}))
                elif action == "delete":
                    try:
                        lectures.delete_download(lecture_id)
                    except OSError as exc:
                        raise tornado.web.HTTPError(409, f"the video is still open: {exc}") from None
                    self.finish(json.dumps({"deleted": True}))
                else:
                    raise tornado.web.HTTPError(400, "action must be download, cancel or delete")
            except lectures.UnknownLecture as exc:
                raise tornado.web.HTTPError(404, str(exc)) from None

    class LectureFiles(tornado.web.StaticFileHandler):
        """Downloaded videos and the cached subtitles (byte ranges for seeking)."""

        @classmethod
        def get_absolute_path(cls, root, path):
            return super().get_absolute_path(str(lectures.folder()), path)

        def validate_absolute_path(self, root, absolute_path):
            return super().validate_absolute_path(str(lectures.folder()), absolute_path)

    class LessonsHandler(APIHandler):
        @tornado.web.authenticated
        async def post(self):
            proc, cancelled = await tornado.ioloop.IOLoop.current().run_in_executor(
                None, lambda: _gnclab("lessons", job="lessons"))
            self.finish(json.dumps({"ok": proc.returncode == 0 and not cancelled, "cancelled": cancelled,
                                    "output": proc.stdout + proc.stderr}))

    class CancelHandler(APIHandler):
        @tornado.web.authenticated
        def post(self):
            job = (self.get_json_body() or {}).get("job")
            if job not in JOBS:
                raise tornado.web.HTTPError(400, "job must be one of: " + ", ".join(JOBS))
            self.finish(json.dumps({"cancelled": cancel(job)}))

    class RunHandler(APIHandler):
        @tornado.web.authenticated
        def post(self):
            body = self.get_json_body() or {}
            try:
                args = api.command_args(str(body.get("cmd", "")), body.get("arg"))
            except api.BadCommand as exc:
                raise tornado.web.HTTPError(400, str(exc)) from None
            manager = self.settings.get("terminal_manager")
            if manager is None:
                raise tornado.web.HTTPError(503, "terminals are not available on this server")
            # The terminal runs the command itself, not a shell: no prompt and no typed-in
            # command line show up, and the terminal closes when the command ends.
            model = manager.create(shell_command=[sys.executable, "-m", "gnclab.cli", *args])
            self.finish(json.dumps({"name": model["name"], "command": " ".join(["gnclab", *args])}))

    from gnclab.app import prefs

    class PrefsHandler(APIHandler):
        @tornado.web.authenticated
        def get(self):
            self.finish(json.dumps(prefs.load()))

        @tornado.web.authenticated
        def post(self):
            try:
                self.finish(json.dumps(prefs.save(self.get_json_body())))
            except prefs.BadPref as exc:
                raise tornado.web.HTTPError(400, str(exc)) from None

    root = url_path_join(base_url, "gnclab")
    return [
        (root, HomeHandler),
        (url_path_join(root, "api", "overview"), OverviewHandler),
        (url_path_join(root, "api", "check"), CheckHandler),
        (url_path_join(root, "api", "lessons"), LessonsHandler),
        (url_path_join(root, "api", "cancel"), CancelHandler),
        (url_path_join(root, "api", "update"), UpdateHandler),
        (url_path_join(root, "api", "lectures"), LecturesHandler),
        (url_path_join(root, "api", "lectures", r"(m\d\d\.L\d+)"), LectureHandler),
        (url_path_join(root, "lectures", "files", r"(m\d\d-L\d+\.(?:mp4|vtt))"), LectureFiles,
         {"path": "."}),
        (url_path_join(root, "api", "run"), RunHandler),
        (url_path_join(root, "api", "prefs"), PrefsHandler),
        (url_path_join(root, "static", "(.*)"), tornado.web.StaticFileHandler, {"path": str(STATIC)}),
    ]


def _load_jupyter_server_extension(serverapp):
    web_app = serverapp.web_app
    web_app.add_handlers(".*$", _handlers(web_app.settings["base_url"]))
    serverapp.log.info("gnclab home screen at %sgnclab", web_app.settings["base_url"])


# ---- gnclab app -------------------------------------------------------------

def _path_with_this_python() -> str:
    """PATH with this Python's script folder first, so terminals find `gnclab`."""
    dirs = [sysconfig.get_path("scripts"), str(Path(sys.executable).parent)]
    old = os.environ.get("PATH", "")
    seen, out = set(), []
    for d in [*dirs, *old.split(os.pathsep)]:
        if d and d not in seen:
            seen.add(d)
            out.append(d)
    return os.pathsep.join(out)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Options of `gnclab app`. Other options go to JupyterLab as they are."""
    p = argparse.ArgumentParser(prog="gnclab app", description="Open the gnclab home screen. "
                                "Other options (for example --allow-root) go to JupyterLab.")
    p.add_argument("--port", type=int, default=0, help="port (default: a free one)")
    p.add_argument("--ip", default="127.0.0.1", help="address to listen on (default 127.0.0.1)")
    p.add_argument("--no-browser", action="store_true", help="do not open a browser")
    p.add_argument("--token", default=None,
                   help="access token (default: a new random one; the desktop app passes its own)")
    p.add_argument("--no-build", action="store_true",
                   help="do not build missing lesson notebooks first")
    args, extra = p.parse_known_args(argv)
    args.jupyter_args = extra
    return args


def jupyter_argv(args: argparse.Namespace, token: str) -> list[str]:
    """The JupyterLab command-line options that `gnclab app` starts with."""
    from gnclab.paths import repo_root
    argv = [
        f"--ServerApp.root_dir={repo_root()}",
        f"--ServerApp.ip={args.ip}",
        f"--ServerApp.port={args.port}",
        "--ServerApp.port_retries=50",
        "--ServerApp.jpserver_extensions", "gnclab.app=True",
        "--ServerApp.default_url=/gnclab",
        "--LabApp.default_url=/gnclab",
        f"--IdentityProvider.token={token}",
        # No news feed and no update check: the app makes no calls to the internet
        # (lab_settings/overrides.json turns off the "Jupyter news?" question; page_config.json
        # turns off the extension manager, the debugger and the property inspector, UX-21).
        "--LabApp.news_url=",
        "--LabApp.check_for_updates_class=jupyterlab.NeverCheckForUpdate",
        f"--LabApp.app_settings_dir={LAB_SETTINGS}",
        # window.jupyterapp in the JupyterLab frame: the home page saves open files before a
        # check and before the desktop window closes, and opens files without a reload.
        "--LabApp.expose_app_in_browser=True",
    ]
    if args.no_browser:
        argv.append("--no-browser")
    # Options given to `gnclab app` replace these defaults (Jupyter refuses
    # an option given twice).
    extra = list(getattr(args, "jupyter_args", []))
    given = {e.split("=", 1)[0] for e in extra if e.startswith("--")}
    return [a for a in argv if a.split("=", 1)[0] not in given] + extra


def launch(argv: list[str] | None = None) -> int:
    """`gnclab app`: build missing notebooks, then start JupyterLab with the home screen."""
    args = parse_args(argv)
    if not args.no_build:
        from gnclab.notebooks import build
        print("\n".join(build(False, None).lines(None)), flush=True)
    os.environ["PATH"] = _path_with_this_python()
    from jupyterlab.labapp import LabApp
    LabApp.launch_instance(argv=jupyter_argv(args, args.token or secrets.token_urlsafe(24)))
    return 0
