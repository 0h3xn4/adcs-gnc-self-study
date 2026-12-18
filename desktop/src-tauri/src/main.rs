//! gnclab desktop app.
//!
//! The app carries a standalone Python with gnclab and every dependency
//! (`resources/python`) and the course files of its version
//! (`resources/course`). At each start it:
//!
//! 1. installs or updates the learner's course folder (default
//!    `Documents/gnclab`) with `python -m gnclab.course sync`, which never
//!    touches the learner's own files;
//! 2. starts `gnclab app` (JupyterLab with the gnclab home screen) on
//!    127.0.0.1, on a free port, with a new random token;
//! 3. shows the home screen in its window.
//!
//! When the window closes, it asks the server to shut down (so Jupyter stops
//! its kernels and terminals), then stops it.
//!
//! Environment variables (for tests and for people who want another folder):
//! - `GNCLAB_DESKTOP_COURSE_DIR`: the course folder;
//! - `GNCLAB_DESKTOP_SMOKE`: a file path; the app writes a report there once
//!   the home screen has loaded, then quits (used by CI).

#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::fs;
use std::io::{Read, Write};
use std::net::{TcpListener, TcpStream};
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Mutex;
use std::time::{Duration, Instant};

use serde::{Deserialize, Serialize};
use tauri::menu::{AboutMetadata, Menu, MenuEvent, MenuItem, PredefinedMenuItem, Submenu};
use tauri::webview::{NewWindowResponse, PageLoadEvent};
use tauri::{AppHandle, Emitter, Listener, Manager, RunEvent, Url, WebviewUrl, WebviewWindowBuilder, WindowEvent};

const START_TIMEOUT: Duration = Duration::from_secs(240);
/// The longest wait for the home page to save open files before the window closes.
const CLOSE_SAVE_TIMEOUT: Duration = Duration::from_secs(6);
/// The home page answers the close question in its title: `gnclab-close:<n>:<word>`.
const CLOSE_SIGNAL: &str = "gnclab-close:";

#[derive(Clone, Serialize, Default)]
struct Status {
    text: String,
    error: bool,
    log: Option<String>,
}

#[derive(Serialize, Deserialize, Default)]
struct Settings {
    course_dir: Option<PathBuf>,
}

struct Server {
    child: Option<Child>,
    port: u16,
    token: String,
    home_url: Option<String>,
}

struct AppState {
    status: Mutex<Status>,
    server: Mutex<Server>,
    smoke: Option<PathBuf>,
    /// The home page's last word on a close request: "asking", "close" or "stay".
    close_word: Mutex<Option<String>>,
    /// A close request waits for the home page.
    closing: AtomicBool,
    /// The home page agreed: the next close request goes through.
    close_ok: AtomicBool,
}

fn set_status(app: &AppHandle, text: &str, error: bool, log: Option<String>) {
    let status = Status { text: text.to_string(), error, log };
    if let Some(state) = app.try_state::<AppState>() {
        *state.status.lock().unwrap() = status.clone();
    }
    let _ = app.emit("status", status);
}

fn fail(app: &AppHandle, text: &str, log: String) {
    set_status(app, text, true, Some(log.clone()));
    if let Some(state) = app.try_state::<AppState>() {
        if let Some(path) = &state.smoke {
            let _ = fs::write(path, format!("FAILED: {text}\n{log}\n"));
            app.exit(1);
        }
    }
}

/// The standalone Python inside the app.
fn python_exe(resources: &Path) -> PathBuf {
    if cfg!(windows) {
        resources.join("python").join("python.exe")
    } else {
        resources.join("python").join("bin").join("python3")
    }
}

fn random_token() -> String {
    let mut bytes = [0u8; 24];
    getrandom::fill(&mut bytes).expect("no random numbers from the operating system");
    bytes.iter().map(|b| format!("{b:02x}")).collect()
}

fn free_port() -> std::io::Result<u16> {
    Ok(TcpListener::bind(("127.0.0.1", 0))?.local_addr()?.port())
}

/// The course folder: `GNCLAB_DESKTOP_COURSE_DIR`, else the saved setting,
/// else `Documents/gnclab` (the home folder if there is no Documents folder).
fn course_dir(app: &AppHandle) -> PathBuf {
    if let Some(dir) = std::env::var_os("GNCLAB_DESKTOP_COURSE_DIR") {
        return PathBuf::from(dir);
    }
    let settings_file = app.path().app_config_dir().ok().map(|d| d.join("settings.json"));
    if let Some(file) = &settings_file {
        if let Ok(text) = fs::read_to_string(file) {
            if let Ok(Settings { course_dir: Some(dir) }) = serde_json::from_str::<Settings>(&text) {
                return dir;
            }
        }
    }
    let base = dirs::document_dir().or_else(dirs::home_dir).unwrap_or_else(|| PathBuf::from("."));
    let dir = base.join("gnclab");
    if let Some(file) = settings_file {
        if let Some(parent) = file.parent() {
            let _ = fs::create_dir_all(parent);
        }
        let _ = fs::write(&file, serde_json::to_string_pretty(&Settings { course_dir: Some(dir.clone()) }).unwrap());
    }
    dir
}

/// Small `gnclab` launchers in `<course>/.gnclab/bin`, so terminals in the app
/// and Claude Code in the course folder can run `gnclab ...` with the app's Python.
fn write_launchers(bin: &Path, python: &Path) -> std::io::Result<()> {
    fs::create_dir_all(bin)?;
    if cfg!(windows) {
        fs::write(bin.join("gnclab.cmd"), format!("@\"{}\" -m gnclab.cli %*\r\n", python.display()))?;
    } else {
        let path = bin.join("gnclab");
        fs::write(&path, format!("#!/bin/sh\nexec \"{}\" -m gnclab.cli \"$@\"\n", python.display()))?;
        #[cfg(unix)]
        {
            use std::os::unix::fs::PermissionsExt;
            fs::set_permissions(&path, fs::Permissions::from_mode(0o755))?;
        }
    }
    Ok(())
}

fn command(python: &Path, course: &Path, bin: &Path, jupyter_dir: &Path) -> Command {
    let mut cmd = Command::new(python);
    let mut path = vec![bin.to_path_buf()];
    if let Some(dir) = python.parent() {
        path.push(dir.to_path_buf());
    }
    if let Some(old) = std::env::var_os("PATH") {
        path.extend(std::env::split_paths(&old));
    }
    let mut pythonpath = vec![course.to_path_buf()];
    if let Some(old) = std::env::var_os("PYTHONPATH") {
        pythonpath.extend(std::env::split_paths(&old));
    }
    cmd.current_dir(course)
        .env("PATH", std::env::join_paths(path).unwrap_or_default())
        .env("PYTHONPATH", std::env::join_paths(pythonpath).unwrap_or_default())
        .env("GNCLAB_ROOT", course)
        .env("GNCLAB_PROGRESS_DIR", course.join("progress"))
        .env("GNCLAB_DESKTOP", "1")
        .env("PYTHONIOENCODING", "utf-8")
        .env("PYTHONUTF8", "1")
        .env("PYTHONNOUSERSITE", "1")
        // The app's own Jupyter settings, apart from any other Jupyter install.
        .env("JUPYTER_CONFIG_DIR", jupyter_dir.join("config"))
        .env("JUPYTERLAB_SETTINGS_DIR", jupyter_dir.join("lab-settings"))
        .env("JUPYTERLAB_WORKSPACES_DIR", jupyter_dir.join("lab-workspaces"))
        .env_remove("PYTHONHOME")
        .env_remove("VIRTUAL_ENV")
        .stdin(Stdio::null());
    #[cfg(windows)]
    {
        use std::os::windows::process::CommandExt;
        const CREATE_NO_WINDOW: u32 = 0x0800_0000;
        cmd.creation_flags(CREATE_NO_WINDOW);
    }
    cmd
}

/// One HTTP request to the local server. Returns the status code and body.
fn http(port: u16, method: &str, path: &str, token: &str) -> std::io::Result<(u16, String)> {
    let mut s = TcpStream::connect_timeout(&([127, 0, 0, 1], port).into(), Duration::from_secs(2))?;
    s.set_read_timeout(Some(Duration::from_secs(30)))?;
    write!(
        s,
        "{method} {path} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nAuthorization: token {token}\r\n\
         Content-Length: 0\r\nConnection: close\r\n\r\n"
    )?;
    let mut raw = Vec::new();
    s.read_to_end(&mut raw)?;
    let text = String::from_utf8_lossy(&raw).to_string();
    let code = text.split_whitespace().nth(1).and_then(|c| c.parse().ok()).unwrap_or(0);
    let body = text.split_once("\r\n\r\n").map(|(_, b)| b.to_string()).unwrap_or_default();
    Ok((code, body))
}

fn tail(path: &Path, n: usize) -> String {
    let text = fs::read_to_string(path).unwrap_or_default();
    let lines: Vec<&str> = text.lines().collect();
    lines[lines.len().saturating_sub(n)..].join("\n")
}

fn start(app: AppHandle) {
    let resources = match app.path().resource_dir() {
        Ok(r) => r,
        Err(e) => return fail(&app, "The app cannot find its files.", e.to_string()),
    };
    let python = python_exe(&resources);
    if !python.exists() {
        return fail(&app, "The app's Python is missing.", python.display().to_string());
    }
    let course = course_dir(&app);
    let data = app.path().app_data_dir().unwrap_or_else(|_| course.join(".gnclab"));
    let logs = app.path().app_log_dir().unwrap_or_else(|_| data.join("logs"));
    let _ = fs::create_dir_all(&logs);
    // In the course folder, so Claude Code (the examiner) finds it too (CLAUDE.md).
    let bin = course.join(".gnclab").join("bin");
    if let Err(e) = write_launchers(&bin, &python) {
        return fail(&app, "The app cannot write its gnclab launcher.", e.to_string());
    }
    let jupyter_dir = data.join("jupyter");

    set_status(&app, &format!("Preparing your course folder: {}", course.display()), false, None);
    if let Err(e) = fs::create_dir_all(&course) {
        return fail(&app, "The app cannot create the course folder.", format!("{}: {e}", course.display()));
    }
    let sync = command(&python, &course, &bin, &jupyter_dir)
        .args(["-m", "gnclab.course", "sync"])
        .arg(resources.join("course"))
        .arg(&course)
        .output();
    match sync {
        Ok(out) if out.status.success() => {
            let text = String::from_utf8_lossy(&out.stdout).to_string();
            let _ = fs::write(logs.join("course-sync.log"), &text);
        }
        Ok(out) => {
            let log = format!("{}{}", String::from_utf8_lossy(&out.stdout), String::from_utf8_lossy(&out.stderr));
            return fail(&app, "The course folder could not be prepared.", log);
        }
        Err(e) => return fail(&app, "The app's Python did not start.", e.to_string()),
    }

    set_status(&app, "Starting the course server…", false, None);
    let port = match free_port() {
        Ok(p) => p,
        Err(e) => return fail(&app, "No free network port on this computer.", e.to_string()),
    };
    let token = random_token();
    let log_file = logs.join("server.log");
    let log = match fs::File::create(&log_file) {
        Ok(f) => f,
        Err(e) => return fail(&app, "The app cannot write its log.", e.to_string()),
    };
    let child = command(&python, &course, &bin, &jupyter_dir)
        .args(["-m", "gnclab.cli", "app", "--no-browser", "--port", &port.to_string(), "--token", &token])
        .arg("--ServerApp.port_retries=0")
        .stdout(log.try_clone().expect("log file"))
        .stderr(log)
        .spawn();
    let child = match child {
        Ok(c) => c,
        Err(e) => return fail(&app, "The course server did not start.", e.to_string()),
    };
    {
        let state = app.state::<AppState>();
        let mut server = state.server.lock().unwrap();
        server.child = Some(child);
        server.port = port;
        server.token = token.clone();
    }

    let started = Instant::now();
    loop {
        if let Ok((200, _)) = http(port, "GET", "/api/status", &token) {
            break;
        }
        let exited = {
            let state = app.state::<AppState>();
            let mut server = state.server.lock().unwrap();
            server.child.as_mut().and_then(|c| c.try_wait().ok().flatten())
        };
        if let Some(code) = exited {
            return fail(&app, &format!("The course server stopped ({code})."), tail(&log_file, 40));
        }
        if started.elapsed() > START_TIMEOUT {
            return fail(&app, "The course server did not answer in time.", tail(&log_file, 40));
        }
        std::thread::sleep(Duration::from_millis(400));
    }

    let url = format!("http://127.0.0.1:{port}/gnclab?token={token}");
    app.state::<AppState>().server.lock().unwrap().home_url = Some(url.clone());
    set_status(&app, "Opening the home screen…", false, None);
    if let Some(window) = app.get_webview_window("main") {
        match url.parse() {
            Ok(u) => {
                if let Err(e) = window.navigate(u) {
                    fail(&app, "The window could not open the home screen.", e.to_string());
                }
            }
            Err(e) => fail(&app, "Bad home screen address.", e.to_string()),
        }
    }
}

/// Ask Jupyter to shut down (it stops kernels and terminals), then make sure
/// the process is gone.
fn stop_server(app: &AppHandle) {
    let Some(state) = app.try_state::<AppState>() else { return };
    let mut server = state.server.lock().unwrap();
    let Some(mut child) = server.child.take() else { return };
    let _ = http(server.port, "POST", "/api/shutdown", &server.token);
    let until = Instant::now() + Duration::from_secs(8);
    while Instant::now() < until {
        if let Ok(Some(_)) = child.try_wait() {
            return;
        }
        std::thread::sleep(Duration::from_millis(200));
    }
    let _ = child.kill();
    let _ = child.wait();
}

/// Pages of the app itself: the start page and the local course server.
fn is_local(url: &Url) -> bool {
    matches!(url.scheme(), "tauri" | "asset" | "ipc" | "about" | "data" | "blob")
        || matches!(url.host_str(), Some("127.0.0.1" | "localhost" | "tauri.localhost" | "ipc.localhost"))
}

/// Web links (a new app version, references in the lessons) open in the
/// system browser, not in the app window.
fn open_outside(url: &Url) {
    if matches!(url.scheme(), "http" | "https" | "mailto") {
        let _ = open::that_detached(url.as_str());
    }
}

/// The window's close button: let the home page stop a running exam only after a question,
/// and save the files open in JupyterLab (UX-01, UX-05), then close. The start page (no
/// server yet, or a start error) closes at once. If the page does not answer, the window
/// closes after CLOSE_SAVE_TIMEOUT.
fn on_close_requested(app: &AppHandle, api: &tauri::CloseRequestApi) {
    let state = app.state::<AppState>();
    if state.close_ok.load(Ordering::SeqCst) || state.server.lock().unwrap().home_url.is_none() {
        return;
    }
    api.prevent_close();
    if state.closing.swap(true, Ordering::SeqCst) {
        return; // the page is still answering the last request
    }
    *state.close_word.lock().unwrap() = None;
    let Some(window) = app.get_webview_window("main") else { return };
    if window.eval("window.gnclabBeforeClose ? window.gnclabBeforeClose() : (document.title = 'gnclab-close:0:close')").is_err() {
        state.close_ok.store(true, Ordering::SeqCst);
        let _ = window.destroy();
        return;
    }
    let app = app.clone();
    std::thread::spawn(move || {
        let state = app.state::<AppState>();
        let started = Instant::now();
        let close = loop {
            let word = state.close_word.lock().unwrap().clone();
            match word.as_deref() {
                Some("close") => break true,
                Some("stay") => break false,
                Some("asking") => {} // the learner answers a question: no time limit
                _ if started.elapsed() > CLOSE_SAVE_TIMEOUT => break true,
                _ => {}
            }
            std::thread::sleep(Duration::from_millis(50));
        };
        state.closing.store(false, Ordering::SeqCst);
        if close {
            state.close_ok.store(true, Ordering::SeqCst);
            if let Some(window) = app.get_webview_window("main") {
                let _ = window.destroy();
            }
        }
    });
}

fn smoke_report(app: &AppHandle) {
    let state = app.state::<AppState>();
    let Some(path) = state.smoke.clone() else { return };
    let (port, token) = {
        let s = state.server.lock().unwrap();
        (s.port, s.token.clone())
    };
    let report = match http(port, "GET", "/gnclab/api/overview", &token) {
        Ok((200, body)) => format!("OK home screen loaded\n{body}\n"),
        Ok((code, body)) => format!("FAILED: overview answered {code}\n{body}\n"),
        Err(e) => format!("FAILED: overview: {e}\n"),
    };
    let ok = report.starts_with("OK");
    let _ = fs::write(path, report);
    app.exit(if ok { 0 } else { 1 });
}

/// A small menu bar, as desktop apps have (UX-22): File > Quit, View > zoom and the three
/// views, Help > Help and About. The home page does the work (window.gnclabMenu); on the start
/// page the items do nothing yet. Keys are shown in the labels: the page itself handles them,
/// also inside the JupyterLab frame, so the menu sets no accelerators of its own.
fn build_menu(app: &AppHandle) -> tauri::Result<Menu<tauri::Wry>> {
    let item = |id: &str, label: &str| MenuItem::with_id(app, id, label, true, None::<&str>);
    let file = Submenu::with_items(app, "File", true, &[&item("quit", "Quit")?])?;
    let view = Submenu::with_items(app, "View", true, &[
        &item("home", "Home (Alt+1)")?,
        &item("lab", "JupyterLab (Alt+2)")?,
        &item("lectures", "Lectures (Alt+3)")?,
        &PredefinedMenuItem::separator(app)?,
        &item("zoom-in", "Zoom in (Ctrl +)")?,
        &item("zoom-out", "Zoom out (Ctrl -)")?,
        &item("zoom-reset", "Actual size (Ctrl 0)")?,
    ])?;
    let about = AboutMetadata {
        name: Some("gnclab".into()),
        version: Some(app.package_info().version.to_string()),
        comments: Some("A self-study course in spacecraft attitude, GNC and flight dynamics.".into()),
        ..Default::default()
    };
    let help = Submenu::with_items(app, "Help", true, &[
        &item("help", "Help (F1)")?,
        &PredefinedMenuItem::about(app, Some("About gnclab"), Some(about))?,
    ])?;
    Menu::with_items(app, &[&file, &view, &help])
}

fn on_menu(app: &AppHandle, event: MenuEvent) {
    let Some(window) = app.get_webview_window("main") else { return };
    let id = event.id().as_ref().to_string();
    if id == "quit" {
        let _ = window.close(); // the close question and the save run as for the window's X
        return;
    }
    if ["home", "lab", "lectures", "zoom-in", "zoom-out", "zoom-reset", "help"].contains(&id.as_str()) {
        let _ = window.eval(&format!("window.gnclabMenu && window.gnclabMenu({id:?})"));
    }
}

fn main() {
    let smoke = std::env::var_os("GNCLAB_DESKTOP_SMOKE").map(PathBuf::from);
    let app = tauri::Builder::default()
        .manage(AppState {
            status: Mutex::new(Status { text: "Starting…".into(), ..Default::default() }),
            server: Mutex::new(Server { child: None, port: 0, token: String::new(), home_url: None }),
            smoke,
            close_word: Mutex::new(None),
            closing: AtomicBool::new(false),
            close_ok: AtomicBool::new(false),
        })
        .on_menu_event(on_menu)
        .on_window_event(|window, event| {
            if let WindowEvent::CloseRequested { api, .. } = event {
                on_close_requested(window.app_handle(), api);
            }
        })
        .on_page_load(|webview, payload| {
            if payload.event() != PageLoadEvent::Finished {
                return;
            }
            let app = webview.app_handle().clone();
            let is_home = {
                let state = app.state::<AppState>();
                let server = state.server.lock().unwrap();
                server.home_url.is_some() && payload.url().path() == "/gnclab"
            };
            if is_home {
                std::thread::spawn(move || smoke_report(&app));
            }
        })
        .setup(|app| {
            let menu = build_menu(app.handle())?;
            WebviewWindowBuilder::new(app, "main", WebviewUrl::App("index.html".into()))
                .title("gnclab")
                .menu(menu)
                .inner_size(1280.0, 860.0)
                .min_inner_size(800.0, 560.0)
                // Zoom keys stay off here: the home page handles Ctrl +/-/0 and Ctrl+wheel, also
                // in the JupyterLab frame, keeps the level, and asks for set_webview_zoom
                // (capabilities/course-zoom.json, the only Tauri call a course page may make).
                .on_navigation(|url| {
                    if is_local(url) {
                        return true;
                    }
                    open_outside(url);
                    false
                })
                .on_document_title_changed(|window, title| {
                    if let Some(rest) = title.strip_prefix(CLOSE_SIGNAL) {
                        let word = rest.rsplit(':').next().unwrap_or("").to_string();
                        *window.app_handle().state::<AppState>().close_word.lock().unwrap() = Some(word);
                    } else if !title.is_empty() {
                        // The window title names the view ("Lectures – gnclab", UX-22).
                        let _ = window.set_title(&title);
                    }
                })
                .on_new_window(|url, _features| {
                    if is_local(&url) {
                        NewWindowResponse::Allow
                    } else {
                        open_outside(&url);
                        NewWindowResponse::Deny
                    }
                })
                .build()?;
            let handle = app.handle().clone();
            // The start page asks for the current status once it listens.
            let h = handle.clone();
            app.listen("start-page-ready", move |_| {
                let status = h.state::<AppState>().status.lock().unwrap().clone();
                let _ = h.emit("status", status);
            });
            std::thread::spawn(move || start(handle));
            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("error while building the gnclab app");
    app.run(|handle, event| {
        if let RunEvent::Exit = event {
            stop_server(handle);
        }
    });
}
