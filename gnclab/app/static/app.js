// gnclab home screen. Talks to the gnclab Jupyter server extension
// (gnclab/app/server.py) and opens notebooks and files in JupyterLab.
"use strict";

const BASE = window.GNCLAB_BASE_URL || "/";
const api = (path) => BASE + "gnclab/api/" + path;
const labUrl = (rel) => BASE + "lab/tree/" + rel.split("/").map(encodeURIComponent).join("/");

// Timing limits, in one place (UX-18). The rule: feedback in 0.1 s, a busy sign above 1 s,
// above 10 s the elapsed time and Cancel. The desktop window's own limits are in
// desktop/src-tauri/src/main.rs (CLOSE_SAVE_TIMEOUT: 6 s for the save before the window closes).
const TIMING = {
  busySignMs: 1000,        // a wait shows a busy sign after this
  busyCancelMs: 10000,     // ... and the elapsed time and Cancel after this
  busyTickMs: 250,         // how often the elapsed time is drawn
  labSaveLimitMs: 5000,    // the longest wait for JupyterLab to save the open files
  labWantedMs: 15000,      // the longest time the lesson bar waits for an asked file to open
  labStartPollMs: 250,     // how often the page looks whether JupyterLab has started
  labStartLimitMs: 30000,  // ... and how long it looks
  positionSaveMs: 5000,    // how often a playing video saves its position
  downloadPollMs: 1500,    // how often a running download shows its progress
  zoomStatusMs: 1500,      // how long "Zoom 125 %" stays on screen
  closeTitleMs: 1000,      // when the window title comes back after "stay" at a close
  undoMs: 8000,            // how long "Undo" stays after "Delete offline copy"
  announceMs: 50,          // pause before a screen reader message, so that a repeated one is read
};

// JupyterLab runs in a frame of this page (same server), so the desktop app
// needs only one window. Links switch to the JupyterLab tab.
let currentTab = "home";
let pageTitle = "Home – gnclab";   // the window title names the view (UX-15)

// Screen readers: short news (a check has ended) without moving the focus.
function announce(text) {
  const box = document.getElementById("announce");
  box.textContent = "";
  setTimeout(() => { box.textContent = text; }, TIMING.announceMs);   // a new text is read even if it is the same
}

// Status marks with words for screen readers (UX-15): learned (passed again after a delay),
// practised (every step done once, a review is still to come), started, not started.
function statusMark(l) {
  return statusIcon(l.mark);
}

const STATUS_WORDS = { learned: "learned", practised: "practised", started: "started", new: "not started" };

function statusIcon(kind) {
  const word = STATUS_WORDS[kind];
  return el("span", { class: "status " + kind, role: "img", "aria-label": word, title: word }, svgIcon(STATUS_SHAPES[kind], "0 0 20 20", ""));
}

// ---- icons: line drawings in the text colour, hidden from screen readers (the label names the action)

const SVG_NS = "http://www.w3.org/2000/svg";
const ICONS = {
  home: [["path", { d: "M3.5 10.5 12 3.5l8.5 7" }], ["path", { d: "M5.5 9v11h4.5v-6h4v6h4.5V9" }]],
  code: [["path", { d: "m8.5 7-5 5 5 5" }], ["path", { d: "m15.5 7 5 5-5 5" }], ["path", { d: "m13.5 4.5-3 15" }]],
  play: [["circle", { cx: 12, cy: 12, r: 9 }], ["path", { d: "M10 8.6v6.8l5.6-3.4z", fill: "currentColor" }]],
  help: [["circle", { cx: 12, cy: 12, r: 9 }], ["path", { d: "M9.6 9.4a2.5 2.5 0 1 1 3.4 2.4c-.6.3-1 .8-1 1.5v.4" }],
         ["path", { d: "M12 16.8h.01" }]],
  close: [["path", { d: "M6.5 6.5l11 11M17.5 6.5l-11 11" }]],
  list: [["path", { d: "M9 6.5h11M9 12h11M9 17.5h11" }], ["path", { d: "M4.5 6.5h.01M4.5 12h.01M4.5 17.5h.01" }]],
  check: [["path", { d: "M4.5 12.5 9.5 17.5 19.5 6.5" }]],
  target: [["circle", { cx: 12, cy: 12, r: 8.5 }], ["circle", { cx: 12, cy: 12, r: 4.5 }], ["path", { d: "M12 12h.01" }]],
};
const STATUS_SHAPES = {
  new: [["circle", { cx: 10, cy: 10, r: 7, fill: "none", stroke: "currentColor", "stroke-width": 1.8 }]],
  started: [["circle", { cx: 10, cy: 10, r: 7, fill: "none", stroke: "currentColor", "stroke-width": 1.8 }],
            ["path", { d: "M10 3a7 7 0 0 1 0 14z", fill: "currentColor" }]],
  practised: [["circle", { cx: 10, cy: 10, r: 7, fill: "none", stroke: "currentColor", "stroke-width": 1.8 }],
              ["circle", { cx: 10, cy: 10, r: 3.6, fill: "currentColor" }]],
  learned: [["circle", { cx: 10, cy: 10, r: 8, fill: "currentColor" }],
         ["path", { d: "m6.4 10.2 2.4 2.4 4.8-5", class: "tick", fill: "none", "stroke-width": 1.9,
                    "stroke-linecap": "round", "stroke-linejoin": "round" }]],
};

function svgIcon(parts, viewBox = "0 0 24 24", cls = "icon") {
  const svg = document.createElementNS(SVG_NS, "svg");
  const line = { fill: "none", stroke: "currentColor", "stroke-width": 1.8, "stroke-linecap": "round", "stroke-linejoin": "round" };
  for (const [k, v] of Object.entries({ viewBox, "aria-hidden": "true", focusable: "false", ...(cls ? { class: cls, ...line } : {}) })) {
    svg.setAttribute(k, v);
  }
  for (const [tag, attrs] of parts) {
    const node = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
    svg.append(node);
  }
  return svg;
}

// Buttons of the page with data-icon="name" get the icon before their label; data-status
// spans (the help) get a status mark.
function addIcons(root = document) {
  for (const node of root.querySelectorAll("[data-icon]")) {
    if (!node.querySelector("svg")) node.prepend(svgIcon(ICONS[node.dataset.icon]));
  }
  for (const node of root.querySelectorAll("[data-status]")) {
    if (!node.firstChild) node.replaceWith(statusIcon(node.dataset.status));
  }
}

// One segment per lesson, coloured as its status mark (the words are in the meta line).
function lessonMeter(lessons) {
  return el("span", { class: "meter", "aria-hidden": "true" },
    ...lessons.map((l) => el("span", { class: l.mark === "new" ? "" : l.mark })));
}

function showTab(name) {
  const lab = document.getElementById("lab");
  if (name === "lab" && !lab.getAttribute("src")) setLabSrc(BASE + "lab");
  const views = { home: document.getElementById("home"), lab, lectures: document.getElementById("lectures") };
  for (const [key, view] of Object.entries(views)) view.hidden = key !== name;
  document.getElementById("lessonbar").hidden = name !== "lab";
  currentTab = name;
  pageTitle = { home: "Home", lab: "JupyterLab", lectures: "Lectures" }[name] + " – gnclab";
  if (!document.title.startsWith("gnclab-close:")) document.title = pageTitle;
  showLabLoading();
  // The panel shows on Home and JupyterLab (a check report next to the code, UX-02), an exam
  // only on Home. Elsewhere it is only hidden: a running command goes on, and the top bar
  // shows a marker that brings it back (UX-01).
  showPanelArea();
  if (name !== "lectures") document.getElementById("video").pause();
  for (const key of Object.keys(views)) {
    const t = document.getElementById("tab-" + key);
    t.classList.toggle("active", key === name);
    if (key === name) t.setAttribute("aria-current", "page"); else t.removeAttribute("aria-current");
  }
  if (!document.getElementById("help").hidden) showHelp(true);
  showTree(false);
  renderTree();
  if (name === "home") load();
  if (name === "lectures") loadLectures();
}

// The running JupyterLab in the frame (window.jupyterapp: --LabApp.expose_app_in_browser),
// or null while it loads or if it is not there.
function labApp() {
  try {
    const app = document.getElementById("lab").contentWindow.jupyterapp;
    return app && app.commands ? app : null;
  } catch (e) { return null; }
}


// Saves every changed file that is open in JupyterLab (UX-03, UX-05): a check grades the
// files on disk, and JupyterLab saves by itself only every 15 s (lab_settings/overrides.json).
async function saveAllInLab() {
  const app = labApp();
  if (!app || !app.commands.hasCommand("docmanager:save-all")) return;
  const limit = new Promise((resolve) => setTimeout(resolve, TIMING.labSaveLimitMs));
  await Promise.race([app.commands.execute("docmanager:save-all").catch(() => {}), limit]);
}

// Opens a course file in the running JupyterLab. A new frame address would load all of
// JupyterLab again (seconds) and drop unsaved edits after a "Leave page?" question (UX-04).
async function openInLab(rel) {
  labWanted = rel;
  setTimeout(() => { if (labWanted === rel) labWanted = null; }, TIMING.labWantedMs);
  const app = labApp();
  showTab("lab");
  if (app) {
    try { await app.commands.execute("docmanager:open", { path: rel }); return; } catch (e) { /* load it below */ }
  }
  setLabSrc(labUrl(rel));
}

// JupyterLab needs 1-6 s to start: a busy sign covers the empty frame until it has restored
// its layout (timing rule: a busy sign above 1 s).
let labLoading = false;

function setLabSrc(url) {
  labLoading = true;
  showLabLoading();
  document.getElementById("lab").src = url;
}

function showLabLoading() {
  document.getElementById("lab-loading").hidden = !(labLoading && currentTab === "lab");
}

function labStarted() {
  labLoading = false;
  showLabLoading();
}

function xsrf() {
  const m = document.cookie.match(/(?:^|;\s*)_xsrf=([^;]*)/);
  return m ? decodeURIComponent(m[1]) : "";
}

async function call(path, body) {
  const opts = body === undefined ? {} : {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-XSRFToken": xsrf() },
    body: JSON.stringify(body),
  };
  const res = await fetch(api(path), { credentials: "same-origin", ...opts });
  if (!res.ok) {
    let msg = res.status + " " + res.statusText;
    try { msg = (await res.json()).message || msg; } catch (e) { /* not JSON */ }
    const err = new Error(msg);
    err.status = res.status;
    throw err;
  }
  return res.json();
}

// Error messages (UX-14): what happened, the cause, and the next step, in plain words.
// e.status is the HTTP status; no status: the server did not answer at all.
const RESTART = "Close the app and open it again. Your work is saved in your course folder.";

function explain(what, e, causes = {}) {
  const status = e && e.status;
  if (causes[status]) return { what, ...causes[status] };
  if (!status) return { what, cause: "The course server of this app does not answer: it stopped.", next: RESTART };
  if (status === 403) return { what, cause: "The session of this page has ended.", next: RESTART };
  if (status === 409) return { what, cause: e.message, next: "" };   // its text gives the next step
  return { what, cause: "The course server reported: " + e.message + ".",
           next: "Try again. If it happens again: " + RESTART };
}

function problemText(p) {
  return [p.what, p.cause, p.next].filter(Boolean).join("\n");
}

function problemBox(p, retry) {
  return el("div", { class: "problem", role: "alert" },
    el("strong", {}, p.what),
    el("p", { class: "cause" }, p.cause),
    p.next ? el("p", {}, p.next) : null,
    retry ? el("button", { type: "button", onclick: retry }, "Try again") : null);
}

function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "class") node.className = v;
    else if (k.startsWith("on")) node.addEventListener(k.slice(2), v);
    else if (v !== null && v !== undefined && v !== false) node.setAttribute(k, v);
  }
  for (const c of children) if (c !== null && c !== undefined) node.append(c);
  return node;
}

// lesson: the lesson the link belongs to (the JupyterLab tab's lesson bar then shows it).
function labLink(rel, label, cls = "button", lesson = null) {
  return el("a", { class: cls, href: labUrl(rel), onclick: (ev) => {
    ev.preventDefault();
    if (lesson) {
      setBarLesson(lesson);
      setLast({ kind: "lesson", id: lesson, file: rel.startsWith("workspace/") ? "code" : "notebook" });
    }
    openInLab(rel);
  } }, label);
}

// ---- panel: check output or a terminal -----------------------------------

// The panel shows one session: a check report or a terminal that runs one gnclab command.
// session = { cmd, label, running }; running is true until the command ends.
let term = null, socket = null, termName = null, fit = null, session = null;

// Commands whose stop loses work: an exam records nothing until its last answer
// (gnclab/exam.py). Drills, derivations and reviews save each answer at once.
const STOP_LOSES_WORK = {
  exam: {
    title: "Stop the exam?",
    text: "The exam is still running. If you stop it now, nothing is recorded and your answers in this attempt are lost.",
    keep: "Continue the exam",
    stop: "Stop the exam",
  },
};

function closeTerminal() {
  if (socket) { socket.onmessage = null; socket.close(); socket = null; }
  if (term) { term.dispose(); term = null; }
  if (termName) {
    fetch(BASE + "api/terminals/" + encodeURIComponent(termName), {
      method: "DELETE", credentials: "same-origin", headers: { "X-XSRFToken": xsrf() },
    }).catch(() => {});
    termName = null;
  }
  fit = null;
}

// Asks in the page's own dialog (a native confirm() does not show in every desktop web view).
// Resolves true if the learner chose to stop. The safe choice has the focus.
function askToStop(words) {
  const dlg = document.getElementById("confirm");
  document.getElementById("confirm-title").textContent = words.title;
  document.getElementById("confirm-text").textContent = words.text;
  document.getElementById("confirm-keep").textContent = words.keep;
  document.getElementById("confirm-stop").textContent = words.stop;
  dlg.returnValue = "keep";
  return new Promise((resolve) => {
    dlg.addEventListener("close", () => resolve(dlg.returnValue === "stop"), { once: true });
    dlg.showModal();
    document.getElementById("confirm-keep").focus();
  });
}

// True if the current session may end (nothing runs, or the learner agreed to stop it).
async function mayEndSession() {
  if (!session || !session.running) return true;
  const words = STOP_LOSES_WORK[session.cmd];
  if (!words) return true;
  if (!panelFits(currentTab)) showTab("home");
  return askToStop(words);
}

// Can the current session's panel show on this tab? An exam shows only on Home: its rules
// allow no lessons and no code (gnclab/exam.py).
function panelFits(tab) {
  if (tab === "home") return true;
  return tab === "lab" && !(session && STOP_LOSES_WORK[session.cmd]);
}

function showPanelArea() {
  const visible = Boolean(session) && panelFits(currentTab);
  document.getElementById("panel").hidden = !visible;
  document.body.classList.toggle("panel-open", visible);   // the JupyterLab frame ends above it
  if (visible && fit && term) requestAnimationFrame(() => { if (fit) fit.fit(); });
  showSessionMarker();
}

// Top-bar marker: a command still runs while the panel is out of sight.
function showSessionMarker() {
  const marker = document.getElementById("session-marker");
  const visible = Boolean(session && session.running && !panelFits(currentTab));
  marker.hidden = !visible;
  if (visible) {
    marker.textContent = "\u25CF " + session.label + " is running \u2013 show";
    marker.setAttribute("aria-label", session.label + " is running. Show it on the home screen.");
  }
}

async function showPanel(cmd, label) {
  if (!(await mayEndSession())) return false;
  closeTerminal();
  session = { cmd, label, running: true };
  document.getElementById("panel-title").textContent = label;
  document.getElementById("panel-output").hidden = true;
  document.getElementById("panel-term").hidden = true;
  document.getElementById("panel-hint").hidden = true;
  if (!panelFits(currentTab)) showTab("home"); else showPanelArea();
  return true;
}

function endSession() {
  if (session) session.running = false;
  showSessionMarker();
}

async function hidePanel() {
  if (!(await mayEndSession())) return;
  closeTerminal();
  session = null;
  showPanelArea();
  load();
}

// ---- waits: busy sign, elapsed time, Cancel (UX-12) ----------------------------------------
// Timing rule: feedback at once; above 1 s a busy sign; above 10 s the elapsed time and Cancel
// (TIMING.busySignMs, TIMING.busyCancelMs). A check cannot show a percent: the grader does not report how far it is.

function startBusy(text, job) {
  const box = document.getElementById("panel-busy");
  const label = document.getElementById("panel-busy-text");
  const cancel = document.getElementById("panel-cancel");
  const t0 = Date.now();
  label.textContent = text;
  cancel.disabled = false;
  cancel.textContent = "Cancel";
  cancel.onclick = async () => {
    cancel.disabled = true;
    cancel.textContent = "Cancelling…";
    try { await call("cancel", { job }); } catch (e) { cancel.disabled = false; cancel.textContent = "Cancel"; }
  };
  const tick = () => {
    const ms = Date.now() - t0;
    box.hidden = ms < TIMING.busySignMs;
    if (ms >= TIMING.busyCancelMs) {
      label.textContent = text + " " + Math.floor(ms / 1000) + " s";
      cancel.hidden = !job;
    }
  };
  const timer = setInterval(tick, TIMING.busyTickMs);
  tick();
  return () => {
    clearInterval(timer);
    box.hidden = true;
    cancel.hidden = true;
    cancel.onclick = null;
  };
}

async function runCheck(lesson) {
  if (!(await showPanel("check", "gnclab check " + lesson))) return;
  const mine = session;
  const out = document.getElementById("panel-output");
  out.hidden = false;
  out.classList.remove("error");
  out.textContent = "Saving open files…";
  await saveAllInLab();
  if (session !== mine) return;
  out.textContent = "Running the " + lesson + " grader…";
  const stopBusy = startBusy("Checking " + lesson + "…", "check");
  try {
    const r = await call("check", { lesson });
    if (session === mine) {
      out.textContent = r.cancelled
        ? "You cancelled the check of " + lesson + ". Click Check to run it again." : r.output;
      const sum = /(\d+)\/(\d+) checks passed/.exec(r.output || "");
      announce(r.cancelled ? "Check of " + lesson + " cancelled."
        : "Check of " + lesson + " ended" + (sum ? ": " + sum[0] : "") + ". The report is in the panel.");
    }
  } catch (e) {
    if (session === mine) {
      out.classList.add("error");
      out.textContent = problemText(explain("The check of " + lesson + " did not run.", e));
    }
  }
  stopBusy();
  if (session === mine) endSession();
  load();
}

async function runInTerminal(cmd, arg) {
  const label = ["gnclab", cmd, arg].filter(Boolean).join(" ");
  if (!(await showPanel(cmd, label))) return;
  const mine = session;
  const box = document.getElementById("panel-term");
  box.hidden = false;
  box.textContent = "";
  let r;
  try {
    r = await call("run", { cmd, arg: arg || "" });
  } catch (e) {
    if (session === mine) {
      box.classList.add("error");
      box.textContent = problemText(explain(label + " did not start.", e, {
        503: { cause: "This server has no terminals.", next: "Run the command in a terminal of your computer: " + label },
      }));
      endSession();
    }
    return;
  }
  if (session !== mine) {  // the learner closed the panel while the terminal started
    termName = r.name;
    closeTerminal();
    return;
  }
  termName = r.name;
  const token = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  term = new window.Terminal({ convertEol: true, fontSize: 14, cursorBlink: true, fontFamily: token("--font-mono"),
    theme: { background: token("--term-bg"), foreground: token("--term-fg"), cursor: token("--term-cursor"),
             selectionBackground: token("--term-select") } });
  fit = new window.FitAddon.FitAddon();
  term.loadAddon(fit);
  term.open(box);
  // No keyboard trap (WCAG 2.1.2): Tab and Shift+Tab move the focus out of the terminal as
  // everywhere else (no gnclab prompt needs a Tab), and Escape moves it to Close.
  term.attachCustomKeyEventHandler((ev) => {
    if (ev.type !== "keydown") return true;
    if (ev.key === "Tab" && !ev.ctrlKey && !ev.altKey && !ev.metaKey) return false;
    if (ev.key === "Escape") {
      ev.preventDefault();                       // this Escape does not also close the panel
      document.getElementById("panel-close").focus();
      return false;
    }
    return true;
  });
  document.getElementById("panel-hint").hidden = false;
  fit.fit();
  const proto = location.protocol === "https:" ? "wss://" : "ws://";
  socket = new WebSocket(proto + location.host + BASE + "terminals/websocket/" + encodeURIComponent(r.name));
  socket.onopen = () => {
    socket.send(JSON.stringify(["set_size", term.rows, term.cols, box.clientHeight, box.clientWidth]));
    term.focus();
  };
  socket.onmessage = (ev) => {
    const msg = JSON.parse(ev.data);
    if (msg[0] === "stdout") term.write(msg[1]);
    if (msg[0] === "disconnect") {
      term.write("\r\n[finished: press Close]\r\n");
      if (session === mine) endSession();
    }
  };
  term.onData((data) => { if (socket && socket.readyState === 1) socket.send(JSON.stringify(["stdin", data])); });
  term.onResize(({ rows, cols }) => {
    if (socket && socket.readyState === 1) socket.send(JSON.stringify(["set_size", rows, cols, box.clientHeight, box.clientWidth]));
  });
}

window.addEventListener("resize", () => { if (fit && term) fit.fit(); });

// Escape closes the panel (a running exam asks first). In the terminal, the first Escape
// only leaves it (see runInTerminal).
document.addEventListener("keydown", (ev) => {
  if (ev.key !== "Escape" || ev.defaultPrevented || ev.ctrlKey || ev.altKey || ev.metaKey) return;
  if (document.getElementById("confirm").open || document.getElementById("panel").hidden) return;
  ev.preventDefault();
  hidePanel();
});

// ---- next steps ------------------------------------------------------------

const PATH_RE = /((?:notebooks|workspace|projects|labs|docs)\/[\w./-]+\.(?:ipynb|py|md|c|h))/g;

// One set of terms (UX-11): the Next steps use the words of the buttons (Check, Drill, Derive,
// Review, Take the exam) and name lessons and files, not paths; the command for a terminal and
// the path are in the tooltip.
const COMMAND_TERMS = { check: "Check", drill: "Drill", derive: "Derive", review: "Review now",
                        entry: "Entry test", recall: "Recall first", worked: "Worked example", selfcheck: "Check yourself", pretest: "Try before you read",
                        exam: "Take the exam", interview: "Interview questions" };

function pathName(path) {
  const hit = allLessons().find(({ lesson }) => lesson.notebook === path);
  if (hit) return { text: "lesson " + hit.lesson.id, lesson: hit.lesson.id };
  const file = path.split("/").pop();
  if (path.startsWith("workspace/")) return { text: "your code " + file };
  if (path.startsWith("projects/")) return { text: "project brief " + file };
  if (path.startsWith("labs/")) return { text: "drone lab " + file };
  return { text: file };
}

function richStep(text) {
  const li = el("li");
  // "grader at 3/10" is the Check count of the lesson rows.
  const parts = text.replace(/\bgrader at (\d+\/\d+)/g, "Check $1").split(/(`[^`]+`)/);
  for (const part of parts) {
    const m = part.match(/^`gnclab (\w+)(?: ([\w.\-]+))?`$/);
    if (m) {
      const [, cmd, arg] = m;
      const label = (COMMAND_TERMS[cmd] || cmd) + (arg ? " " + arg : "");
      const btn = el("button", { type: "button", class: "cmd primary", title: "Terminal: gnclab " + cmd + (arg ? " " + arg : "") }, label);
      btn.addEventListener("click", () => (cmd === "check" ? runCheck(arg) : runInTerminal(cmd, arg)));
      li.append(btn);
      continue;
    }
    if (part.startsWith("`")) { li.append(el("code", {}, part.slice(1, -1))); continue; }
    let last = 0;
    for (const pm of part.matchAll(PATH_RE)) {
      li.append(part.slice(last, pm.index));
      const name = pathName(pm[1]);
      const link = labLink(pm[1], name.text, "", name.lesson || null);
      link.title = pm[1];
      li.append(link);
      last = pm.index + pm[1].length;
    }
    li.append(part.slice(last));
  }
  return li;
}

// ---- modules ---------------------------------------------------------------

function chip(label, cls) { return el("span", { class: "chip " + (cls || "") }, label); }

function lessonChips(l) {
  const g = l.grader;
  const gradeCls = l.grader_done ? "ok" : l.regressed ? "bad" : g ? "warn" : "";
  return [
    // The same words as the buttons (UX-11): Check, Derive, Drill.
    chip("Check " + (g ? g.passed + "/" + g.total : "–") + (l.regressed ? " broke" : ""), gradeCls),
    chip("Derive " + l.derivations.done + "/" + l.derivations.total,
         l.derivations.total && l.derivations.done === l.derivations.total ? "ok" : ""),
    chip("Drill " + l.drilled.done + "/" + l.drilled.total,
         l.drilled.done === l.drilled.total ? "ok" : ""),
    // Learned: concepts passed again after a delay. Due: their review date has come.
    l.due ? chip("Review due", "warn")
      : chip("Learned " + l.learned.done + "/" + l.learned.total,
             l.learned.total && l.learned.done === l.learned.total ? "ok" : ""),
  ];
}

// "More" list: the actions that are not the next step (UX-08: fewer choices at once). A
// disclosure (details/summary): it opens with Enter, Space or a click; Escape closes it.
function moreList(label, items) {
  items = items.filter(Boolean);
  if (!items.length) return null;
  const d = el("details", { class: "more" },
    el("summary", { class: "button", "aria-label": label }, "More"),
    el("div", { class: "more-items" }, ...items));
  d.addEventListener("toggle", () => {
    if (!d.open) return;
    for (const other of document.querySelectorAll("details.more[open]")) if (other !== d) other.open = false;
  });
  d.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape" && d.open) {
      ev.preventDefault();                      // closes the list, not the panel
      d.open = false;
      d.querySelector("summary").focus();
    }
  });
  d.addEventListener("click", (ev) => {        // a chosen action closes the list
    if (ev.target.closest(".more-items > *")) d.open = false;
  });
  return d;
}

document.addEventListener("click", (ev) => {   // a click elsewhere closes an open list
  for (const d of document.querySelectorAll("details.more[open]")) if (!d.contains(ev.target)) d.open = false;
});

// The lesson's next step: open the lesson, then check, derive, drill; drill again when its
// concepts are due for review.
function nextAction(l) {
  if (!l.notebook_exists || (!l.started && !l.grader)) return "lesson";
  if (!l.grader_done) return "check";
  if (l.derivations.next) return "derive";
  if (l.drilled.done < l.drilled.total || l.due) return "drill";
  return "lesson";
}

function lessonRow(mod, l) {
  const chips = el("td", { class: "chips" }, ...lessonChips(l));
  // Each name says its lesson: 42 buttons "Check" are 42 different actions (UX-15).
  const named = (node, label) => { if (node) node.setAttribute("aria-label", label + " " + l.id); return node; };
  const button = (label, onclick) => named(el("button", { type: "button", onclick }, label), label);
  const actions = {
    lesson: l.notebook_exists ? named(labLink(l.notebook, "Open lesson", "button", l.id), "Open lesson")
      : named(el("button", { type: "button", onclick: buildNotebooks, title: "Build the missing lesson notebooks" }, "Build lesson"), "Build lesson"),
    code: mod.workspace ? named(labLink(mod.workspace, "Code", "button", l.id), "Code") : null,
    check: button("Check", () => runCheck(l.id)),
    derive: l.derivations.next ? button("Derive", () => runInTerminal("derive", l.derivations.next)) : null,
    drill: button("Drill", () => runInTerminal("drill", l.id)),
    lecture: button("Watch the lecture", () => watchLecture(l.id)),
  };
  const next = nextAction(l);
  if (!l.done || l.due) actions[next].classList.add("primary");
  const rest = Object.entries(actions).filter(([k]) => k !== next).map(([, a]) => a);
  const cell = el("td", { class: "actions" }, actions[next], moreList("More actions for " + l.id, rest));
  return el("tr", {},
    el("td", { class: "title" }, statusMark(l), " ", el("strong", {}, l.id), " ", l.title,
       el("span", { class: "muted small nowrap" }, " · " + l.minutes + " min")),
    chips, cell);
}

function moduleMeta(mod) {
  const learned = mod.lessons.filter((l) => l.mark === "learned").length;
  const exam = mod.exam.passed ? "exam passed" : mod.exam.best !== null ? "exam " + mod.exam.best + "/10" : "";
  return learned + "/" + mod.lessons.length + " learned" + (exam ? " · " + exam : "");
}

function modNamed(node, label) { node.setAttribute("aria-label", label); return node; }

// The selected module of the course tree, in the centre of Home (one module at a time).
function moduleBlock(mod) {
  const done = mod.lessons.filter((l) => l.done).length;
  // The exam is the next step once every lesson is done; it stays open to take at any time.
  const examNext = !mod.exam.passed && done === mod.lessons.length;
  return el("section", { class: "module", "data-id": mod.id, "aria-labelledby": "module-h-" + mod.id },
    el("h2", { class: "module-head", id: "module-h-" + mod.id },
      el("span", { class: "module-id" }, mod.id),
      el("span", {}, mod.title),
      lessonMeter(mod.lessons),
      el("span", { class: "module-meta muted" }, moduleMeta(mod))),
    el("table", { class: "lessons" }, el("tbody", {}, ...mod.lessons.map((l) => {
      const row = lessonRow(mod, l);
      row.dataset.id = l.id;
      return row;
    }))),
    el("div", { class: "module-foot" },
      el("button", { type: "button", class: examNext ? "primary" : "", "aria-label": "Take the exam " + mod.id,
                     onclick: () => runInTerminal("exam", mod.id) }, "Take the exam"),
      mod.project ? modNamed(labLink(mod.project, "Project brief"), "Project brief " + mod.id) : null,
      moreList("More actions for " + mod.id, [
        el("button", { type: "button", "aria-label": "Drill the module " + mod.id, onclick: () => runInTerminal("drill", mod.id) }, "Drill the module"),
        el("button", { type: "button", "aria-label": "Interview questions " + mod.id, onclick: () => runInTerminal("interview", mod.id) }, "Interview questions"),
        mod.hardware ? modNamed(labLink(mod.hardware, "Drone lab"), "Drone lab " + mod.id) : null,
      ]),
      el("span", { class: "muted small" }, "Offline, 10 questions; " + mod.exam.pass_mark + "/10 opens the next module"),
      mod.hardware_note ? el("span", { class: "small note" }, "Drone: " + mod.hardware_note) : null));
}

async function buildNotebooks() {
  if (!(await showPanel("lessons", "gnclab lessons"))) return;
  const mine = session;
  const out = document.getElementById("panel-output");
  out.hidden = false;
  out.textContent = "Building notebooks…";
  const stopBusy = startBusy("Building notebooks…", "lessons");
  let text;
  try {
    const r = await call("lessons", {});
    text = r.cancelled ? "You cancelled the build. Click Build lesson to run it again." : r.output;
  } catch (e) { text = problemText(explain("The notebooks were not built.", e)); }
  stopBusy();
  if (session === mine) { out.textContent = text; endSession(); }
  load();
}

// ---- load ------------------------------------------------------------------

let overview = null;   // the last /gnclab/api/overview answer

// ---- preferences and "Continue" (UX-09) -------------------------------------------------
// Kept in the course folder (/gnclab/api/prefs): the page's localStorage is new at each start.

let prefs = { zoom: 1, last: null, lecture_positions: {}, lectures_watched: [], help_open: false,
              panel_h: null, tree_w: null, help_w: null, subtitles: false };

function savePref(key, value) {
  prefs[key] = value;
  call("prefs", { [key]: value }).catch(() => {});
}

function setLast(place) {
  const old = prefs.last;
  if (old && old.kind === place.kind && old.id === place.id && old.file === place.file) return;
  savePref("last", place);
  showContinue();
  renderTree();
}

// The Continue button opens the last lesson (notebook or code) or lecture (at its position).
function showContinue() {
  const box = document.getElementById("continue");
  const last = prefs.last;
  const hit = last && allLessons().find(({ lesson }) => lesson.id === last.id);
  box.hidden = !hit;
  if (!hit) return;
  const { mod, lesson } = hit;
  let label, where, go;
  if (last.kind === "lecture") {
    const at = prefs.lecture_positions[lesson.id];
    label = "Continue the lecture";
    where = lesson.id + " " + lesson.title + (at ? " at " + fmtTime(at) : "");
    go = () => watchLecture(lesson.id);
  } else {
    const code = last.file === "code" && mod.workspace;
    label = code ? "Continue the code" : "Continue the lesson";
    where = lesson.id + " " + lesson.title;
    go = () => {
      setBarLesson(lesson.id);
      openInLab(code ? mod.workspace : lesson.notebook);
    };
  }
  box.replaceChildren(el("button", { type: "button", class: "primary", onclick: go }, label),
    " ", el("span", {}, where));
}

// ---- lesson bar (JupyterLab tab) ---------------------------------------------------
// Check and Drill next to the code, for the lesson of the file open in JupyterLab (UX-02,
// UX-09): the learner need not go back to Home and find the lesson's row.

let barLesson = null;
// The file the learner just asked for. While JupyterLab restores its last layout it brings
// other files to the front; the bar ignores them until this file is in front.
let labWanted = null;

function allLessons() {
  return overview ? overview.modules.flatMap((m) => m.lessons.map((l) => ({ mod: m, lesson: l }))) : [];
}

function setBarLesson(id) {
  barLesson = id;
  fillLessonBar();
  renderTree();
}

// The lesson of a file that JupyterLab shows: its notebook, or (workspace code) the lesson
// already in the bar if it is of that module, else the module's first lesson not done.
function lessonOfPath(path) {
  const hit = allLessons().find(({ lesson }) => lesson.notebook === path);
  if (hit) return hit.lesson.id;
  const m = /^workspace\/(m\d\d)/.exec(path || "");
  if (!m || !overview) return null;
  const mod = overview.modules.find((x) => x.id === m[1]);
  if (!mod) return null;
  if (barLesson && barLesson.startsWith(mod.id + ".")) return barLesson;
  return (mod.lessons.find((l) => !l.done) || mod.lessons[0]).id;
}

function fillLessonBar() {
  const select = document.getElementById("lessonbar-lesson");
  if (!overview) return;
  if (!select.options.length) {
    select.append(el("option", { value: "" }, "Choose a lesson"),
      ...overview.modules.map((m) => el("optgroup", { label: m.id + " " + m.title },
        ...m.lessons.map((l) => el("option", { value: l.id }, l.id + " " + l.title)))));
  }
  select.value = barLesson || "";
  const hit = allLessons().find(({ lesson }) => lesson.id === barLesson);
  document.getElementById("lessonbar-check").disabled = !hit;
  document.getElementById("lessonbar-drill").disabled = !hit;
  document.getElementById("lessonbar-progress").replaceChildren(...(hit ? lessonChips(hit.lesson) : []));
}

// Follow the file that the learner brings to the front in JupyterLab.
function followLab(app) {
  if (!app.shell || !app.shell.currentChanged) return;
  // At its start JupyterLab restores its last layout and can bring an older tab to the front
  // after the file that was asked for: until then the pin (labWanted) stays.
  let restored = false;
  const done = () => {
    restored = true;
    const w = app.shell.currentWidget;
    if (labWanted && w && w.context && w.context.path === labWanted) labWanted = null;
  };
  Promise.resolve(app.restored).then(done, done);
  app.shell.currentChanged.connect((_, args) => {
    const w = args.newValue;
    const path = w && w.context && w.context.path;
    if (labWanted) {
      if (path !== labWanted) return;
      if (restored) labWanted = null;
    }
    const id = lessonOfPath(path);
    if (!id) return;
    if (id !== barLesson) setBarLesson(id);
    setLast({ kind: "lesson", id, file: path.startsWith("workspace/") ? "code" : "notebook" });
  });
}

document.getElementById("lab").addEventListener("load", () => {
  let tries = 0;
  const wait = setInterval(() => {          // jupyterapp appears once JupyterLab has started
    const app = labApp();
    if (app || ++tries * TIMING.labStartPollMs > TIMING.labStartLimitMs) {
      clearInterval(wait);
      if (app) followLab(app);
      Promise.resolve(app && app.restored).then(labStarted, labStarted);
    }
  }, TIMING.labStartPollMs);
});
document.getElementById("lessonbar-lesson").addEventListener("change", (ev) => setBarLesson(ev.target.value || null));
document.getElementById("lessonbar-check").addEventListener("click", () => barLesson && runCheck(barLesson));
document.getElementById("lessonbar-drill").addEventListener("click", () => barLesson && runInTerminal("drill", barLesson));

async function load() {
  let data;
  try {
    data = await call("overview");
  } catch (e) {
    document.getElementById("due").replaceChildren(problemBox(explain("Your progress cannot be shown.", e), load));
    document.getElementById("next-steps").replaceChildren();
    return;
  }
  overview = data;
  fillLessonBar();
  showContinue();
  const lessons = data.modules.flatMap((m) => m.lessons);
  document.getElementById("course-total").textContent = lessons.filter((l) => l.mark === "learned").length + "/"
    + lessons.length + " lessons learned · " + data.modules.filter((m) => m.exam.passed).length + "/"
    + data.modules.length + " exams passed";
  document.getElementById("version").textContent = data.version;
  document.getElementById("root").textContent = data.root;
  document.getElementById("help-root").textContent = data.root;
  document.getElementById("root-line").hidden = false;
  const due = document.getElementById("due");
  due.replaceChildren();
  const dueD = data.due_derivations || 0;
  if (data.due > 0 || dueD > 0) {
    const parts = [data.due > 0 ? data.due + " concept(s)" : "", dueD > 0 ? dueD + " derivation(s)" : ""].filter(Boolean);
    if (data.spacing_note) {   // DID-18: one tap away
      const w = el("details", { class: "why" }, el("summary", {}, data.spacing_note.title),
        el("ul", {}, data.spacing_note.points.map((p) => el("li", {}, p))));
      due.append(w);
    }
    due.prepend(el("p", {}, parts.join(" and ") + " due for review. ",
      el("button", { type: "button", class: "primary", onclick: () => runInTerminal("review") }, "Review now")));
  }
  // weekly goal (DID-19): progress toward it, from recorded practice time
  if (data.goal) {
    const g = data.goal;
    due.append(el("p", { class: "goal-line" }, g.minutes
      ? `This week: ${g.done} of ${g.minutes} min practised. ${g.done >= g.minutes ? "Goal reached." : `${g.minutes - g.done} min to go.`}`
      : `This week: ${g.done} min practised. Set a weekly goal in a terminal: gnclab goal 120.`));
  }
  document.getElementById("next-steps").replaceChildren(...data.next.map(richStep));
  showModule();
}

// ---- course tree (layout rule: navigation on the left) ------------------------------------
// Course > module > lesson with the status of each, on the left of Home and Lectures. In the
// JupyterLab tab it opens from the lesson bar ("Course"): JupyterLab has its own left bar, and
// at 800 px both do not fit. The selected module is the one that Home shows.

let selectedModule = null, moduleChosen = false;
let lectureMarks = null;   // lecture id -> {downloaded}, from /gnclab/api/lectures (null: not known)

function pickModule() {
  if (!overview) return null;
  const mods = overview.modules;
  const has = (id) => id && mods.some((m) => m.id === id);
  if (moduleChosen && has(selectedModule)) return selectedModule;
  const last = prefs.last && prefs.last.id.split(".")[0];
  if (has(last)) return last;
  const open = mods.find((m) => !(m.exam.passed && m.lessons.every((l) => l.done)));
  return (open || mods[0]).id;
}

function currentPlace() {
  if (currentTab === "lab") return barLesson;
  if (currentTab === "lectures") return currentLecture;
  return prefs.last ? prefs.last.id : null;
}

function treeOverlay() { return document.body.classList.contains("tree-overlay"); }

function showTree(open) {
  const tree = document.getElementById("tree");
  const inLab = currentTab === "lab";
  document.body.classList.toggle("tree-shown", !inLab);
  document.body.classList.toggle("tree-overlay", inLab && open);
  tree.hidden = inLab && !open;
  document.getElementById("tree-close").hidden = !inLab;
  document.getElementById("tree-toggle").setAttribute("aria-expanded", String(inLab && open));
  if (inLab && open) {
    const here = tree.querySelector("[aria-current]") || tree.querySelector("button");
    if (here) here.focus();
  }
}

function closeTreeOverlay(focusToggle) {
  if (!treeOverlay()) return;
  showTree(false);
  if (focusToggle) document.getElementById("tree-toggle").focus();
}

function selectModule(id) {
  selectedModule = id;
  moduleChosen = true;
  showModule();
}

function openFromTree(mod, l) {
  if (currentTab === "lectures") {
    if (!lectureMarks || lectureMarks[l.id]) openLecture(l.id);   // unknown: openLecture says why
    return;
  }
  if (currentTab === "lab") {
    closeTreeOverlay(false);
    if (!l.notebook_exists) return;
    setBarLesson(l.id);
    setLast({ kind: "lesson", id: l.id, file: "notebook" });
    openInLab(l.notebook);
    return;
  }
  selectModule(mod.id);
  const row = document.querySelector('#modules tr[data-id="' + l.id + '"]');
  if (!row) return;
  row.scrollIntoView({ block: "center" });
  const action = row.querySelector("td.actions > a, td.actions > button");
  if (action) action.focus();
}

function renderTree() {
  const list = document.getElementById("tree-list");
  if (!overview) return;
  const here = currentPlace();
  const lectures = currentTab === "lectures";
  const focused = document.activeElement && list.contains(document.activeElement)
    ? document.activeElement.dataset.id : null;
  list.replaceChildren(...overview.modules.map((m) => {
    const open = m.id === selectedModule || (here && here.startsWith(m.id + "."));
    const head = el("button", {
      type: "button", class: "tree-mod" + (m.id === selectedModule && currentTab === "home" ? " selected" : ""),
      "aria-expanded": String(Boolean(open)), "data-id": m.id,
      onclick: () => {
        if (currentTab === "home") selectModule(m.id);
        else { selectedModule = open && selectedModule === m.id ? null : m.id; moduleChosen = true; renderTree(); }
      },
    }, el("span", { class: "tree-id" }, m.id), " ", el("span", { class: "tree-title" }, m.title),
       el("span", { class: "tree-meta muted small" }, moduleMeta(m)), lessonMeter(m.lessons));
    const lessons = open ? el("ul", { class: "tree-lessons" }, ...m.lessons.map((l) => {
      const known = lectures && lectureMarks;
      const mark = known
        ? (lectureMarks[l.id] ? [prefs.lectures_watched.includes(l.id) ? " · ✓ watched" : "",
                                 lectureMarks[l.id].downloaded ? " · offline" : ""].join("")
                              : " · no lecture")
        : "";
      return el("li", {}, el("button", {
        type: "button", class: "tree-lesson", "data-id": l.id,
        "aria-current": l.id === here ? "location" : null,
        disabled: known && !lectureMarks[l.id] ? "" : null,
        onclick: () => openFromTree(m, l),
      }, statusMark(l), " ", el("span", { class: "tree-id" }, l.id.split(".")[1]), " ",
         l.title, mark ? el("span", { class: "small mark" }, mark) : null));
    })) : null;
    return el("li", { class: "tree-module" }, head, lessons);
  }));
  if (focused) {
    const again = list.querySelector('[data-id="' + focused + '"]');
    if (again) again.focus();
  }
}

function showModule() {
  if (!overview) return;
  selectedModule = pickModule();
  const mod = overview.modules.find((m) => m.id === selectedModule);
  // Home loads again when it is shown or gets the focus back: keep the "More" lists that are
  // open and the focused control, so that a list does not close under the pointer.
  const box = document.getElementById("modules");
  const keyOf = (n) => { const owner = n.closest("[data-id]"); return owner ? owner.dataset.id : ""; };
  const open = new Set([...box.querySelectorAll("details.more[open]")].map(keyOf));
  const active = box.contains(document.activeElement) ? document.activeElement : null;
  const focusKey = active && [keyOf(active), active.getAttribute("aria-label") || active.textContent];
  box.replaceChildren(moduleBlock(mod));
  box.querySelectorAll("details.more").forEach((d) => { if (open.has(keyOf(d))) d.open = true; });
  if (focusKey) {
    const again = [...box.querySelectorAll("button, a, summary")].find((n) => keyOf(n) === focusKey[0]
      && (n.getAttribute("aria-label") || n.textContent) === focusKey[1]);
    if (again) again.focus();
  }
  renderTree();
}

document.getElementById("tree-toggle").addEventListener("click", () => {
  if (treeOverlay()) closeTreeOverlay(true); else showTree(true);
});
document.getElementById("tree-close").addEventListener("click", () => closeTreeOverlay(true));
document.getElementById("tree").addEventListener("keydown", (ev) => {
  if (ev.key === "Escape" && treeOverlay()) { ev.preventDefault(); closeTreeOverlay(true); }
});
// A click in JupyterLab (another document) takes the focus from this window: the list closes.
window.addEventListener("blur", () => closeTreeOverlay(false));
document.addEventListener("click", (ev) => {
  // composedPath: a click in the tree can re-draw it, and then ev.target is no longer in the page.
  const inside = ev.composedPath().some((n) => n.id === "tree" || n.id === "tree-toggle");
  if (treeOverlay() && !inside) closeTreeOverlay(false);
});

// ---- lectures ----------------------------------------------------------------

let currentLecture = null, lecturePoll = null;
const WATCHED_PART = 0.9;        // a lecture counts as watched from this part of its length

function watchLecture(id) {
  showTab("lectures");
  openLecture(id);
}

function saveLecturePosition(id, seconds) {
  prefs.lecture_positions = { ...prefs.lecture_positions, [id]: Math.floor(seconds) };
  savePref("lecture_positions", prefs.lecture_positions);
}

function markWatched(id) {
  if (prefs.lectures_watched.includes(id)) return;
  savePref("lectures_watched", [...prefs.lectures_watched, id]);
  loadLectures();
}

function fmtTime(t) {
  const s = Math.round(t), m = Math.floor(s / 60);
  return m + ":" + String(s % 60).padStart(2, "0");
}

async function loadLectures() {
  let mods;
  try { mods = await call("lectures"); } catch (e) { lectureMarks = null; renderTree(); return; }
  lectureMarks = Object.fromEntries(mods.flatMap((m) => m.lectures.map((l) => [l.id, { downloaded: l.downloaded }])));
  renderTree();
}

async function openLecture(id) {
  finishDelete();                 // a pending "Delete offline copy" happens now
  currentLecture = id;
  setLast({ kind: "lecture", id });
  const video = document.getElementById("video");
  const err = document.getElementById("video-error");
  document.getElementById("lecture-title").textContent = id + " …";
  err.hidden = true;
  let d;
  try {
    d = await call("lectures/" + id);
  } catch (e) {
    document.getElementById("lecture-title").textContent = id;
    err.replaceChildren(problemBox(explain("The lecture " + id + " cannot be loaded.", e, {
      502: { cause: "There is no connection to GitHub, where the videos are, and this lecture is not kept offline.",
             next: "Connect to the internet and choose the lecture again, or choose a lecture marked \"offline\"." },
      404: { cause: "This lecture is not in the course.", next: "Choose a lecture in the course list." },
    }), () => openLecture(id)));
    err.hidden = false;
    return;
  }
  document.getElementById("lecture-title").textContent = d.id + " " + d.title;
  video.replaceChildren();
  video.poster = d.poster;
  video.src = d.video;
  if (d.subtitles) {
    // Off at first (UX-17): narration and the same text together split the attention. One
    // click turns them on, and the choice is kept.
    const track = el("track", { kind: "subtitles", srclang: "en", label: "English", src: d.subtitles });
    track.addEventListener("load", () => showSubtitles());
    video.append(track);
  }
  document.getElementById("subtitles").hidden = !d.subtitles;
  showSubtitles();
  video.hidden = false;
  video.playbackRate = Number(document.getElementById("speed").value);
  // The position lives in the course folder (prefs): localStorage is new at each app start.
  const saved = prefs.lecture_positions[d.id] || 0;
  let lastSave = 0;
  video.onloadedmetadata = () => { if (saved > 5 && saved < video.duration - 10) video.currentTime = saved; };
  video.ontimeupdate = () => {
    if (video.duration && video.currentTime >= WATCHED_PART * video.duration) markWatched(d.id);
    if (Date.now() - lastSave < TIMING.positionSaveMs) return;
    lastSave = Date.now();
    saveLecturePosition(d.id, video.currentTime);
  };
  video.onpause = () => saveLecturePosition(d.id, video.currentTime);
  // Quick check after the lecture (DID-04): one drill problem per concept of its lesson.
  const quiz = document.getElementById("lecture-quiz");
  const quizBtn = document.getElementById("lecture-quiz-start");
  const quizLesson = allLessons().find(({ lesson }) => lesson.id === d.id);
  quiz.hidden = !quizLesson || !quizLesson.lesson.drilled.total;
  quizBtn.classList.remove("primary");
  document.getElementById("lecture-quiz-text").textContent = quiz.hidden ? ""
    : "After the lecture: " + quizLesson.lesson.drilled.total + " problems, one for each concept of this lesson.";
  quizBtn.setAttribute("aria-label", "Quick check " + d.id);
  quizBtn.onclick = () => runInTerminal("drill", d.id);
  video.onended = () => {
    markWatched(d.id);
    if (quiz.hidden) return;
    quizBtn.classList.add("primary");             // the next step now
    quizBtn.focus({ preventScroll: true });
    quiz.scrollIntoView({ block: "nearest" });
  };
  const lessonLink = document.getElementById("lecture-lesson");
  const notebook = allLessons().find(({ lesson }) => lesson.id === d.id);
  lessonLink.hidden = !(notebook && notebook.lesson.notebook_exists);
  lessonLink.onclick = (ev) => {
    ev.preventDefault();
    setBarLesson(d.id);
    setLast({ kind: "lesson", id: d.id, file: "notebook" });
    openInLab(notebook.lesson.notebook);
  };
  video.onerror = () => {
    err.replaceChildren("This window cannot play the video. ",
      el("a", { href: d.remote_video, target: "_blank", rel: "noopener" }, "Open it in your browser"),
      d.downloaded ? "" : " (on Linux, the gstreamer1.0-libav package adds the video codec).");
    err.hidden = false;
  };
  document.getElementById("chapters").replaceChildren(...d.chapters.map((c) => el("li", {},
    el("a", { href: "#", onclick: (ev) => { ev.preventDefault(); video.currentTime = c.start; video.play(); } },
      el("span", { class: "ts" }, fmtTime(c.start)), el("span", { class: "ct" }, c.title)))));
  document.getElementById("lecture-tools").hidden = false;
  showDownloadState(d);
  loadLectures();
}

function showSubtitles() {
  const video = document.getElementById("video");
  for (const t of video.textTracks) t.mode = prefs.subtitles ? "showing" : "hidden";
  document.getElementById("subtitles").setAttribute("aria-pressed", String(prefs.subtitles));
}

document.getElementById("subtitles").addEventListener("click", () => {
  savePref("subtitles", !prefs.subtitles);
  showSubtitles();
});

// "Delete offline copy" can be undone for a few seconds (UX-23): the file goes after that.
let pendingDelete = null;

function finishDelete() {
  if (!pendingDelete) return;
  const { id, timer } = pendingDelete;
  clearTimeout(timer);
  pendingDelete = null;
  if (currentLecture === id) {   // release the file first (Windows cannot delete an open file)
    const video = document.getElementById("video");
    video.pause();
    video.removeAttribute("src");
    video.load();
  }
  return call("lectures/" + id, { action: "delete" }).catch(() => {}).then(() => {
    if (currentLecture === id) openLecture(id); else loadLectures();
  });
}

function showDownloadState(d) {
  const btn = document.getElementById("lecture-download");
  const state = document.getElementById("lecture-state");
  clearTimeout(lecturePoll);
  const dl = d.download;
  if (dl && dl.running) {
    btn.textContent = "Cancel download";
    btn.disabled = false;
    btn.onclick = async () => {
      btn.disabled = true;
      try { await call("lectures/" + d.id, { action: "cancel" }); } catch (e) { /* it ended */ }
      try { showDownloadState(await call("lectures/" + d.id)); } catch (e) { btn.disabled = false; }
    };
    state.textContent = "Downloading… " + (dl.total ? Math.round(100 * dl.done / dl.total) + " %"
      : (dl.done / 1e6).toFixed(0) + " MB");
    lecturePoll = setTimeout(async () => {
      try { showDownloadState(await call("lectures/" + d.id)); } catch (e) { /* try on next open */ }
    }, TIMING.downloadPollMs);
    return;
  }
  btn.disabled = false;
  btn.hidden = false;
  state.textContent = dl && dl.error
    ? "The download stopped (" + dl.error + "). The video still plays online; \"Keep offline\" tries again."
    : d.downloaded ? "Saved for offline use." : "";
  btn.textContent = d.downloaded ? "Delete offline copy" : "Keep offline" + (d.size_bytes ? " (" + Math.round(d.size_bytes / 1e6) + " MB)" : "");
  btn.onclick = async () => {
    if (d.downloaded) {
      finishDelete();
      btn.hidden = true;
      const undo = el("button", { type: "button", onclick: () => {
        clearTimeout(pendingDelete.timer);
        pendingDelete = null;
        btn.hidden = false;
        showDownloadState(d);
        btn.focus();
      } }, "Undo");
      state.replaceChildren("The offline copy goes in a few seconds. ", undo);
      undo.focus();
      pendingDelete = { id: d.id, timer: setTimeout(() => { btn.hidden = false; finishDelete(); }, TIMING.undoMs) };
      return;
    }
    await call("lectures/" + d.id, { action: "download" });
    openLecture(d.id);
  };
  if (d.downloaded !== undefined && !dl && currentLecture === d.id) loadLectures();
}

document.getElementById("speed").addEventListener("change", (ev) => {
  document.getElementById("video").playbackRate = Number(ev.target.value);
});

// A newer desktop app? (Only the desktop app checks: gnclab/app/updates.py.)
async function checkUpdate() {
  let u;
  try { u = await call("update"); } catch (e) { return; }
  if (!u.enabled || !u.newer) return;
  const box = document.getElementById("update");
  // In the desktop app, the app opens this link in the system browser.
  box.replaceChildren("gnclab " + u.latest + " is out (you have " + u.current + "). ",
    el("a", { href: u.url, target: "_blank", rel: "noopener" }, "Download the new version"),
    ". Your work and progress stay in your course folder.");
  box.hidden = false;
}

// ---- closing the desktop window --------------------------------------------------
// The desktop app calls this before its window closes (main.rs, CloseRequested) and reads the
// answer from the page title, the only channel back that needs no Tauri permission:
// "gnclab-close:<n>:asking" (a question is open), then "...:close" or "...:stay".
let closeAsks = 0;

window.gnclabBeforeClose = async () => {
  const n = ++closeAsks;
  const say = (word) => { document.title = "gnclab-close:" + n + ":" + word; };
  say("asking");
  let close = true;
  try {
    close = await mayEndSession();             // a running exam asks first (UX-01)
    if (close) await saveAllInLab();           // then save the open files (UX-05)
  } finally {
    say(close ? "close" : "stay");
    if (!close) setTimeout(() => { if (closeAsks === n) document.title = pageTitle; }, TIMING.closeTitleMs);
  }
};

// ---- help panel (UX-10) ----------------------------------------------------------------
// The same place on every tab (WCAG 3.2.6): the Help button at the right end of the top bar,
// or F1, opens a panel on the right. It shows the part for the current tab first.

function showHelp(open) {
  const help = document.getElementById("help");
  help.hidden = !open;
  document.body.classList.toggle("help-open", open);
  document.getElementById("help-toggle").setAttribute("aria-expanded", String(open));
  for (const sec of help.querySelectorAll("section[data-tab]")) sec.classList.toggle("current", sec.dataset.tab === currentTab);
  const first = help.querySelector("section.current");
  if (first) help.querySelector(".help-head").after(first);
  if (prefs.help_open !== open) savePref("help_open", open);
  if (fit && term) requestAnimationFrame(() => { if (fit) fit.fit(); });
  if (open) document.getElementById("help-close").focus();
  else if (help.contains(document.activeElement)) document.getElementById("help-toggle").focus();
}

function onHelpKey(ev) {
  if (ev.key !== "F1" || ev.ctrlKey || ev.altKey || ev.metaKey) return;
  ev.preventDefault();
  showHelp(document.getElementById("help").hidden);
}

document.getElementById("help-toggle").addEventListener("click", () => showHelp(document.getElementById("help").hidden));
document.getElementById("help-close").addEventListener("click", () => showHelp(false));
document.getElementById("help").addEventListener("keydown", (ev) => {
  if (ev.key === "Escape") { ev.preventDefault(); showHelp(false); }
});
window.addEventListener("keydown", onHelpKey);
document.getElementById("lab").addEventListener("load", (ev) => {
  try { ev.target.contentWindow.addEventListener("keydown", onHelpKey, { capture: true }); } catch (e) { /* not loaded */ }
});

// ---- zoom (desktop app) ------------------------------------------------------------
// Tauri turns the web view's own zoom keys off. In the desktop app the page zooms the whole
// web view (the JupyterLab frame too) with the usual keys, and keeps the level in the course
// folder: the server's port, and so the page's localStorage, changes at each start
// (UX-07, WCAG 1.4.4). In a normal browser the browser's own zoom does this.

// ---- resizable panels (UX-13) -------------------------------------------------------------
// Rule: window and panels are resizable. Each panel edge is a separator: drag it, click it
// (it steps through a few sizes: no drag needed, WCAG 2.5.7), or use the arrow keys on it.
// The sizes are kept in the course folder (prefs).

const SIZERS = {
  panel: { el: "panel-resize", css: "--panel-h", pref: "panel_h", axis: "y", min: 0.15, max: 0.85, step: 0.05,
           clicks: [0.3, 0.45, 0.7], unit: (v) => v * 100 + "vh", now: () => panelH(),
           fromPointer: (ev) => (window.innerHeight - ev.clientY) / window.innerHeight },
  tree: { el: "tree-resize", css: "--tree-w", pref: "tree_w", axis: "x", min: 160, max: 480, step: 16,
          clicks: [208, 256, 352], unit: (v) => v + "px", now: () => document.getElementById("tree").offsetWidth,
          fromPointer: (ev) => ev.clientX },
  help: { el: "help-resize", css: "--help-w", pref: "help_w", axis: "x-end", min: 240, max: 640, step: 16,
          clicks: [288, 352, 480], unit: (v) => v + "px", now: () => document.getElementById("help").offsetWidth,
          fromPointer: (ev) => window.innerWidth - ev.clientX },
};

function panelH() {
  const panel = document.getElementById("panel");
  return panel.hidden ? (prefs.panel_h || 0.45) : panel.offsetHeight / window.innerHeight;
}

function clampSize(s, v) {
  // A side panel never takes more than half of the window: the work stays readable.
  const max = s.axis === "y" ? s.max : Math.min(s.max, Math.max(s.min, window.innerWidth / 2));
  return Math.min(max, Math.max(s.min, v));
}

function setSize(name, value, keep) {
  const s = SIZERS[name];
  const sep = document.getElementById(s.el);
  if (value === null) {
    document.documentElement.style.removeProperty(s.css);
  } else {
    value = clampSize(s, value);
    if (s.axis !== "y") value = Math.round(value);
    else value = Math.round(value * 1000) / 1000;
    document.documentElement.style.setProperty(s.css, s.unit(value));
  }
  const now = value === null ? s.now() : value;
  sep.setAttribute("aria-valuemin", s.axis === "y" ? Math.round(s.min * 100) : s.min);
  sep.setAttribute("aria-valuemax", s.axis === "y" ? Math.round(s.max * 100) : s.max);
  sep.setAttribute("aria-valuenow", s.axis === "y" ? Math.round(now * 100) : Math.round(now));
  sep.setAttribute("aria-valuetext", s.axis === "y" ? Math.round(now * 100) + " % of the window"
    : Math.round(now) + " pixels");
  if (name === "panel" && fit && term) requestAnimationFrame(() => { if (fit) fit.fit(); });
  if (keep) savePref(s.pref, value);
}

function initSizer(name) {
  const s = SIZERS[name];
  const sep = document.getElementById(s.el);
  let start = null, moved = false;
  sep.addEventListener("pointerdown", (ev) => {
    if (ev.button !== 0) return;
    ev.preventDefault();
    sep.setPointerCapture(ev.pointerId);
    start = { x: ev.clientX, y: ev.clientY };
    moved = false;
    document.body.classList.add("resizing");   // the JupyterLab frame must not take the pointer
  });
  sep.addEventListener("pointermove", (ev) => {
    if (!start) return;
    if (!moved && Math.hypot(ev.clientX - start.x, ev.clientY - start.y) < 4) return;
    moved = true;
    setSize(name, s.fromPointer(ev), false);
  });
  const end = (ev) => {
    if (!start) return;
    start = null;
    document.body.classList.remove("resizing");
    if (moved) { setSize(name, s.fromPointer(ev), true); return; }
    // A click without a drag: the next of a few sizes.
    const now = s.now();
    const next = s.clicks.find((v) => v > now + (s.axis === "y" ? 0.01 : 4)) ?? s.clicks[0];
    setSize(name, next, true);
  };
  sep.addEventListener("pointerup", end);
  sep.addEventListener("pointercancel", () => { start = null; document.body.classList.remove("resizing"); });
  sep.addEventListener("keydown", (ev) => {
    const grow = { y: ["ArrowUp", "ArrowDown"], x: ["ArrowRight", "ArrowLeft"], "x-end": ["ArrowLeft", "ArrowRight"] }[s.axis];
    let v = null;
    if (ev.key === grow[0]) v = s.now() + s.step;
    else if (ev.key === grow[1]) v = s.now() - s.step;
    else if (ev.key === "Home") v = s.min;
    else if (ev.key === "End") v = s.max;
    if (v === null) return;
    ev.preventDefault();
    setSize(name, v, true);
  });
}

for (const name of Object.keys(SIZERS)) initSizer(name);

const ZOOM_STEPS = [0.5, 0.67, 0.75, 0.8, 0.9, 1, 1.1, 1.25, 1.5, 1.75, 2, 2.5, 3];
const tauri = window.__TAURI_INTERNALS__;
let zoom = 1, zoomTimer = null;

function setZoom(value, byLearner) {
  zoom = value;
  tauri.invoke("plugin:webview|set_webview_zoom", { value }).catch(() => {});
  if (!byLearner) return;
  call("prefs", { zoom: value }).catch(() => {});
  const status = document.getElementById("zoom-status");
  status.textContent = "Zoom " + Math.round(value * 100) + " %";
  status.hidden = false;
  clearTimeout(zoomTimer);
  zoomTimer = setTimeout(() => { status.hidden = true; }, TIMING.zoomStatusMs);
}

function zoomStep(dir) {
  let i = 0;
  ZOOM_STEPS.forEach((s, k) => { if (Math.abs(s - zoom) < Math.abs(ZOOM_STEPS[i] - zoom)) i = k; });
  return dir === 0 ? 1 : ZOOM_STEPS[Math.min(ZOOM_STEPS.length - 1, Math.max(0, i + dir))];
}

function onZoomKey(ev) {
  if (!ev.ctrlKey || ev.altKey || ev.metaKey) return;
  let dir;
  if (ev.key === "+" || ev.key === "=" || ev.code === "NumpadAdd") dir = 1;
  else if ((ev.key === "-" && !ev.shiftKey) || ev.code === "NumpadSubtract") dir = -1;  // Ctrl+Shift+- splits a cell
  else if ((ev.key === "0" && !ev.shiftKey) || ev.code === "Numpad0") dir = 0;
  else return;
  ev.preventDefault();
  ev.stopPropagation();
  setZoom(zoomStep(dir), true);
}

function onZoomWheel(ev) {
  if (!ev.ctrlKey || !ev.deltaY) return;
  ev.preventDefault();
  setZoom(zoomStep(ev.deltaY < 0 ? 1 : -1), true);
}

function listenForZoom(win) {
  win.addEventListener("keydown", onZoomKey, { capture: true });
  win.addEventListener("wheel", onZoomWheel, { capture: true, passive: false });
}

call("prefs").then((p) => {
  prefs = { ...prefs, ...p };
  for (const [name, sizer] of Object.entries(SIZERS)) if (prefs[sizer.pref] !== null) setSize(name, prefs[sizer.pref], false);
  showContinue();
  showModule();
  if (prefs.help_open) showHelp(true);
  if (tauri && p.zoom !== 1) setZoom(p.zoom, false);
}).catch(() => {});

// Shortcuts for frequent actions (UX-20): Alt+1/2/3 views, Ctrl+Shift+Enter Check the current
// lesson (JupyterLab uses Shift+Enter and Ctrl+Enter itself). They work in the JupyterLab frame too.
function onShortcut(ev) {
  if (ev.altKey && !ev.ctrlKey && !ev.metaKey && !ev.shiftKey && ["1", "2", "3"].includes(ev.key)) {
    ev.preventDefault();
    ev.stopPropagation();
    showTab({ 1: "home", 2: "lab", 3: "lectures" }[ev.key]);
    return;
  }
  if (ev.key === "Enter" && ev.ctrlKey && ev.shiftKey && !ev.altKey) {
    const lesson = currentTab === "lab" ? barLesson : prefs.last && prefs.last.id;
    if (!lesson) return;
    ev.preventDefault();
    ev.stopPropagation();
    runCheck(lesson);
  }
}

window.addEventListener("keydown", onShortcut, { capture: true });

// The desktop app's menu bar calls this (desktop/src-tauri/src/main.rs, UX-22).
window.gnclabMenu = (cmd) => {
  if (["home", "lab", "lectures"].includes(cmd)) showTab(cmd);
  else if (cmd === "zoom-in" && tauri) setZoom(zoomStep(1), true);
  else if (cmd === "zoom-out" && tauri) setZoom(zoomStep(-1), true);
  else if (cmd === "zoom-reset" && tauri) setZoom(1, true);
  else if (cmd === "help") showHelp(document.getElementById("help").hidden);
};
document.getElementById("lab").addEventListener("load", (ev) => {
  try { ev.target.contentWindow.addEventListener("keydown", onShortcut, { capture: true }); } catch (e) { /* not loaded */ }
});

if (tauri) {
  listenForZoom(window);
  // JupyterLab is a frame of this page (same server): its keys do not reach this window.
  document.getElementById("lab").addEventListener("load", (ev) => {
    try { listenForZoom(ev.target.contentWindow); } catch (e) { /* not loaded */ }
  });
}

document.getElementById("tab-home").addEventListener("click", () => showTab("home"));
document.getElementById("tab-lab").addEventListener("click", () => showTab("lab"));
document.getElementById("tab-lectures").addEventListener("click", () => showTab("lectures"));
// Home is up to date without a Refresh button (UX-16): it loads again when it is shown and
// when the window gets the focus back (progress can change in a terminal or a notebook).
window.addEventListener("focus", () => { if (currentTab === "home") load(); });
document.getElementById("panel-close").addEventListener("click", hidePanel);
document.getElementById("session-marker").addEventListener("click", () => showTab("home"));
addIcons();
showTree(false);
load();
checkUpdate();
