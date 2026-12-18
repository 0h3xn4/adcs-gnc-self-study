// Start page of the desktop app: shows what the app does while the course
// server starts. The Rust side (src/main.rs) sends "status" events and then
// loads the home screen from the local server into this window.
"use strict";
const statusEl = document.getElementById("status");
const logEl = document.getElementById("log");
const hintEl = document.getElementById("hint");
const spinEl = document.getElementById("spin");

function show(ev) {
  const { text, error, log } = ev.payload;
  statusEl.textContent = text;
  statusEl.classList.toggle("error", Boolean(error));
  spinEl.hidden = Boolean(error);
  if (log) {
    logEl.hidden = false;
    logEl.textContent = log;
    logEl.scrollTop = logEl.scrollHeight;   // the last lines say why it stopped (UX-14)
  }
  if (error) hintEl.textContent = "Close the app and start it again. If this happens again, send the log above to the course owner.";
}

if (window.__TAURI__ && window.__TAURI__.event) {
  window.__TAURI__.event.listen("status", show);
  window.__TAURI__.event.emit("start-page-ready", {});
}
