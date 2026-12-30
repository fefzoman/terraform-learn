"use strict";
function readProgress(data, modes) {
  if (!data || data.version !== 1 || !["", "light", "dark"].includes(data.theme) ||
      !data.entries || Object.getPrototypeOf(data.entries) !== Object.prototype) throw Error();
  const entries = {};
  for (const [id, entry] of Object.entries(data.entries)) {
    if (!modes.has(id) || !entry || typeof entry.done !== "boolean" ||
        !modes.get(id).includes(entry.lab) ||
        typeof entry.notes !== "string" || entry.notes.length > 4000) throw Error();
    entries[id] = { done: entry.done, lab: entry.lab, notes: entry.notes };
  }
  return { version: 1, theme: data.theme, entries };
}

function studyOrder(lessons, route) {
  return route === "intensive"
    ? lessons.filter(a => a.dataset.week !== "+").sort((a, b) => Number(a.dataset.week) - Number(b.dataset.week))
    : lessons;
}

if (typeof module === "object") module.exports = Object.assign(readProgress, { studyOrder });

if (typeof document !== "undefined") (() => {
  const key = "terraform-learn.progress.v1";
  const routeKey = "terraform-learn.route";
  const $ = id => document.getElementById(id);
  const lessons = [...document.querySelectorAll(".lesson")];
  const modes = new Map(lessons.map(a => [a.id, [...a.querySelector("select").options].map(o => o.value)]));
  const empty = () => ({ done: false, lab: "", notes: "" });
  const blank = () => ({ version: 1, theme: "", entries: {} });
  const status = text => { $("status").textContent = text; };

  let data = blank();
  let storageWorks = true;
  try {
    if (localStorage.getItem(routeKey) === "intensive") $("study-route").value = "intensive";
    const raw = localStorage.getItem(key);
    if (raw !== null) {
      try { data = readProgress(JSON.parse(raw), modes); }
      catch { status("Saved progress was not readable. A valid backup can be imported."); }
    }
  } catch { storageWorks = false; }
  function save() {
    try { localStorage.setItem(key, JSON.stringify(data)); }
    catch { storageWorks = false; }
    if (!storageWorks) status("Browser storage unavailable. Export progress before leaving.");
    return storageWorks;
  }
  function render() {
    const dark = data.theme === "dark";
    document.documentElement.dataset.theme = dark ? "dark" : "light";
    $("theme").setAttribute("aria-pressed", String(dark));
    const mode = $("study-route").value;
    document.documentElement.dataset.route = mode;
    const order = studyOrder(lessons, mode);
    const next = order.find(a => !data.entries[a.id]?.done);
    $("resume").href = next ? "#" + next.id + "-lab" : "#assessment";
    $("resume").textContent = next ? "Resume: " + next.id.toUpperCase() + " lab →" : "Final assessment →";
    $("next-task").textContent = next ? next.querySelector(".task").textContent : "Assemble your integrated-lab evidence.";
    for (const lesson of lessons) {
      const i = order.indexOf(lesson);
      const previous = i < 0 ? order.findLast(a => lessons.indexOf(a) < lessons.indexOf(lesson)) : order[i - 1];
      const following = i < 0 ? order.find(a => lessons.indexOf(a) > lessons.indexOf(lesson)) : order[i + 1];
      const [back, forward] = lesson.querySelectorAll(".sequence a");
      back.href = "#" + (previous?.id || "home");
      back.textContent = previous ? "← Previous" : "← Overview";
      forward.href = "#" + (following?.id || "assessment");
      forward.textContent = following ? "Next →" : "Final assessment →";
      const form = lesson.querySelector("form");
      const entry = data.entries[lesson.id] || empty();
      form.elements.done.checked = entry.done;
      form.elements.lab.value = entry.lab;
      form.elements.notes.value = entry.notes;
    }
  }
  function route(focus) {
    const target = $(location.hash.slice(1));
    const current = target?.closest("main > article") || $("home");
    for (const a of $("contents").querySelectorAll("a")) {
      if (a.hash === "#" + current.id) a.setAttribute("aria-current", "location");
      else a.removeAttribute("aria-current");
    }
    if (matchMedia("(max-width: 50rem)").matches) $("contents").open = false;
    const heading = target === $("main") ? target :
      target && target !== current && current.contains(target) ? target : current.querySelector("h1,h2");
    if (focus) {
      (target === current ? current : heading).scrollIntoView();
      if (!heading.hasAttribute("tabindex")) heading.tabIndex = -1;
      heading.focus({ preventScroll: true });
    }
  }
  for (const lesson of lessons) {
    const form = lesson.querySelector("form");
    form.hidden = false;
    form.addEventListener("input", () => {
      data.entries[lesson.id] = { done: form.elements.done.checked, lab: form.elements.lab.value,
        notes: form.elements.notes.value };
      save();
      if (document.activeElement !== form.elements.notes) render();
    });
  }
  $("theme").hidden = $("backups").hidden = false;
  $("route-control").hidden = false;
  $("study-route").onchange = () => {
    try { localStorage.setItem(routeKey, $("study-route").value); }
    catch { status("Study route is available in this tab only."); }
    render();
  };
  $("theme").onclick = () => {
    data.theme = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    render();
    save();
  };
  $("export").onclick = () => {
    const a = document.createElement("a");
    const json = JSON.stringify(data, null, 2);
    $("backup-text").value = json;
    a.href = URL.createObjectURL(new Blob([json], { type: "application/json" }));
    a.download = "terraform-learn-progress.json";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  };
  $("import").onclick = () => {
    try {
      const json = $("backup-text").value;
      if (json.length > 524288) throw Error();
      data = readProgress(JSON.parse(json), modes);
      render();
      $("backup-status").textContent = save() ? "Progress restored." : "Restored in this tab only. Export before leaving.";
    } catch { $("backup-status").textContent = "Invalid backup. Current entries kept."; }
  };
  document.querySelector(".skip").onclick = event => {
    event.preventDefault();
    $("main").focus();
  };
  window.addEventListener("hashchange", () => route(true));
  render();
  route(false);
  if (!storageWorks) status("Browser storage unavailable. Export progress before leaving.");
})();
