// gnclab home screen. Talks to the gnclab Jupyter server extension
// (gnclab/app/server.py) and opens notebooks and files in JupyterLab.
"use strict";

const BASE = window.GNCLAB_BASE_URL || "/";
const api = (path) => BASE + "gnclab/api/" + path;
const labUrl = (rel) => BASE + "lab/tree/" + rel.split("/").map(encodeURIComponent).join("/");

// JupyterLab runs in a frame of this page (same server), so the desktop app
// needs only one window. Links switch to the JupyterLab tab.
function showTab(name) {
  const lab = document.getElementById("lab");
  const home = document.getElementById("home");
  const isLab = name === "lab";
  if (isLab && !lab.getAttribute("src")) lab.src = BASE + "lab";
  lab.hidden = !isLab;
  home.hidden = isLab;
  if (isLab) document.getElementById("panel").hidden = true;
  for (const [id, on] of [["tab-home", !isLab], ["tab-lab", isLab]]) {
    const t = document.getElementById(id);
    t.classList.toggle("active", on);
    t.setAttribute("aria-selected", String(on));
  }
  if (!isLab) load();
}

function openInLab(rel) {
  document.getElementById("lab").src = labUrl(rel);
  showTab("lab");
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
    throw new Error(msg);
  }
  return res.json();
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

function labLink(rel, label, cls = "button") {
  return el("a", { class: cls, href: labUrl(rel), onclick: (ev) => { ev.preventDefault(); openInLab(rel); } }, label);
}

// ---- panel: check output or a terminal -----------------------------------

let term = null, socket = null, termName = null, fit = null;

function closeTerminal() {
  if (socket) { socket.close(); socket = null; }
  if (term) { term.dispose(); term = null; }
  if (termName) {
    fetch(BASE + "api/terminals/" + encodeURIComponent(termName), {
      method: "DELETE", credentials: "same-origin", headers: { "X-XSRFToken": xsrf() },
    }).catch(() => {});
    termName = null;
  }
}

function showPanel(title) {
  closeTerminal();
  document.getElementById("panel-title").textContent = title;
  document.getElementById("panel").hidden = false;
  document.getElementById("panel-output").hidden = true;
  document.getElementById("panel-term").hidden = true;
}

function hidePanel() {
  closeTerminal();
  document.getElementById("panel").hidden = true;
  load();
}

async function runCheck(lesson) {
  showPanel("gnclab check " + lesson);
  const out = document.getElementById("panel-output");
  out.hidden = false;
  out.classList.remove("error");
  out.textContent = "Running the " + lesson + " grader…";
  try {
    const r = await call("check", { lesson });
    out.textContent = r.output;
  } catch (e) {
    out.classList.add("error");
    out.textContent = "Could not run the check: " + e.message;
  }
  load();
}

async function runInTerminal(cmd, arg) {
  const label = ["gnclab", cmd, arg].filter(Boolean).join(" ");
  showPanel(label);
  const box = document.getElementById("panel-term");
  box.hidden = false;
  box.textContent = "";
  let r;
  try {
    r = await call("run", { cmd, arg: arg || "" });
  } catch (e) {
    box.textContent = "Could not start " + label + ": " + e.message;
    return;
  }
  termName = r.name;
  term = new window.Terminal({ convertEol: true, fontSize: 14, cursorBlink: true });
  fit = new window.FitAddon.FitAddon();
  term.loadAddon(fit);
  term.open(box);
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
    if (msg[0] === "disconnect") term.write("\r\n[the terminal closed]\r\n");
  };
  term.onData((data) => { if (socket && socket.readyState === 1) socket.send(JSON.stringify(["stdin", data])); });
  term.onResize(({ rows, cols }) => {
    if (socket && socket.readyState === 1) socket.send(JSON.stringify(["set_size", rows, cols, box.clientHeight, box.clientWidth]));
  });
}

window.addEventListener("resize", () => { if (fit && term) fit.fit(); });

// ---- next steps ------------------------------------------------------------

const PATH_RE = /((?:notebooks|workspace|projects|labs|docs)\/[\w./-]+\.(?:ipynb|py|md|c|h))/g;

// Turns `gnclab ...` commands into buttons and course paths into links.
function richStep(text) {
  const li = el("li");
  const parts = text.split(/(`[^`]+`)/);
  for (const part of parts) {
    const m = part.match(/^`gnclab (\w+)(?: ([\w.\-]+))?`$/);
    if (m) {
      const [, cmd, arg] = m;
      const btn = el("button", { type: "button", class: "cmd primary" }, "gnclab " + cmd + (arg ? " " + arg : ""));
      btn.addEventListener("click", () => (cmd === "check" ? runCheck(arg) : runInTerminal(cmd, arg)));
      li.append(btn);
      continue;
    }
    if (part.startsWith("`")) { li.append(el("code", {}, part.slice(1, -1))); continue; }
    let last = 0;
    for (const pm of part.matchAll(PATH_RE)) {
      li.append(part.slice(last, pm.index));
      li.append(labLink(pm[1], pm[1], ""));
      last = pm.index + pm[1].length;
    }
    li.append(part.slice(last));
  }
  return li;
}

// ---- modules ---------------------------------------------------------------

function chip(label, cls) { return el("span", { class: "chip " + (cls || "") }, label); }

function lessonRow(mod, l) {
  const g = l.grader;
  const gradeCls = l.grader_done ? "ok" : l.regressed ? "bad" : g ? "warn" : "";
  const chips = el("td", {},
    chip("checks " + (g ? g.passed + "/" + g.total : "–") + (l.regressed ? " broke" : ""), gradeCls),
    chip("derivations " + l.derivations.done + "/" + l.derivations.total,
         l.derivations.total && l.derivations.done === l.derivations.total ? "ok" : ""),
    chip("drilled " + l.drilled.done + "/" + l.drilled.total,
         l.drilled.done === l.drilled.total ? "ok" : ""));
  const actions = el("td", { class: "actions" },
    l.notebook_exists ? labLink(l.notebook, "Notebook")
      : el("button", { type: "button", onclick: buildNotebooks, title: "Build the missing notebooks" }, "Build notebook"),
    mod.workspace ? labLink(mod.workspace, "Code") : null,
    el("button", { type: "button", class: "primary", onclick: () => runCheck(l.id) }, "Check"),
    el("button", { type: "button", onclick: () => runInTerminal("drill", l.id) }, "Drill"),
    l.derivations.next ? el("button", { type: "button", onclick: () => runInTerminal("derive", l.derivations.next) }, "Derive") : null);
  return el("tr", {},
    el("td", {}, (l.done ? "✅ " : l.started ? "🟨 " : "⬜ "), el("strong", {}, l.id), " ", l.title,
       el("span", { class: "muted small" }, " · " + l.minutes + " min")),
    chips, actions);
}

function moduleBlock(mod, open) {
  const done = mod.lessons.filter((l) => l.done).length;
  const exam = mod.exam.passed ? "exam passed" : mod.exam.best !== null ? "exam " + mod.exam.best + "/10" : "";
  const d = el("details", { class: "module", open: open ? "" : null },
    el("summary", {},
      el("span", { class: "module-id" }, mod.id),
      el("span", {}, mod.title),
      el("span", { class: "module-meta muted" }, done + "/" + mod.lessons.length + " lessons" + (exam ? " · " + exam : ""))),
    el("table", { class: "lessons" }, el("tbody", {}, ...mod.lessons.map((l) => lessonRow(mod, l)))),
    el("div", { class: "module-foot" },
      mod.project ? labLink(mod.project, "Project brief") : null,
      mod.hardware ? labLink(mod.hardware, "Drone lab") : null,
      mod.hardware_note ? el("span", { class: "small" }, "Drone: " + mod.hardware_note) : null,
      el("button", { type: "button", onclick: () => runInTerminal("interview", mod.id) }, "Interview questions"),
      el("button", { type: "button", onclick: () => runInTerminal("drill", mod.id) }, "Drill the module"),
      el("span", { class: "muted small" }, "Oral exam: /examine " + mod.id + " in Claude Code (pass mark " + mod.exam.pass_mark + "/10)")));
  return d;
}

async function buildNotebooks() {
  showPanel("gnclab lessons");
  const out = document.getElementById("panel-output");
  out.hidden = false;
  out.textContent = "Building notebooks…";
  try { out.textContent = (await call("lessons", {})).output; } catch (e) { out.textContent = e.message; }
  load();
}

// ---- load ------------------------------------------------------------------

const openModules = new Set();

async function load() {
  let data;
  try {
    data = await call("overview");
  } catch (e) {
    document.getElementById("next-steps").replaceChildren(el("li", { class: "error" }, "Could not load progress: " + e.message));
    return;
  }
  document.getElementById("version").textContent = data.version;
  document.getElementById("root").textContent = data.root;
  const due = document.getElementById("due");
  due.replaceChildren();
  if (data.due > 0) {
    due.append(el("p", {}, data.due + " concept(s) due for review. ",
      el("button", { type: "button", class: "primary", onclick: () => runInTerminal("review") }, "Review now")));
  }
  document.getElementById("next-steps").replaceChildren(...data.next.map(richStep));
  // Open the first module that is not finished (and any that the learner opened).
  const current = data.modules.find((m) => !(m.exam.passed && m.lessons.every((l) => l.done)));
  const box = document.getElementById("modules");
  for (const d of box.querySelectorAll("details.module[open]")) openModules.add(d.dataset.id);
  box.replaceChildren(...data.modules.map((m) => {
    const d = moduleBlock(m, openModules.has(m.id) || (current && m.id === current.id));
    d.dataset.id = m.id;
    d.addEventListener("toggle", () => (d.open ? openModules.add(m.id) : openModules.delete(m.id)));
    return d;
  }));
}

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

document.getElementById("tab-home").addEventListener("click", () => showTab("home"));
document.getElementById("tab-lab").addEventListener("click", () => showTab("lab"));
document.getElementById("refresh").addEventListener("click", load);
document.getElementById("panel-close").addEventListener("click", hidePanel);
load();
checkUpdate();
