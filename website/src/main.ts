import "./base.css";
import "./styles.css";
import { loadData, type StudyData, type TraceRow } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

const PREFS_KEY = "study-085-bay";
const AXIS_MAX = 80; // percent of the no-cache peak; every peak load in claims.json is below it
const TICKS = [0, 20, 40, 60, 80];

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

function el(tag: string, attrs: Record<string, string> = {}, text?: string): HTMLElement {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
}

const STATUS_TEXT: Record<TraceRow["status"], string> = {
  "at target": "d reached the 1.0-point target",
  "below floor": "d below the 1.0-point precision floor",
  confound: "d below the precision floor; the confound clause applies",
};

function led(row: TraceRow): HTMLElement {
  return el("span", { class: row.status === "at target" ? "led on" : "led", "aria-hidden": "true" });
}

function trayLabel(row: TraceRow, idPrefix: string): HTMLElement {
  const tray = el("div", { class: "tray" });
  const head = el("div", { class: "tray-head" });
  head.append(led(row), el("span", { class: "tray-name", id: `${idPrefix}-title` }, row.trace), el("span", { class: "tray-status", id: `${idPrefix}-status` }, STATUS_TEXT[row.status]));
  const plate = el("dl", { class: "plate pair-list" });
  const pairs: [string, string, boolean][] = [
    ["LRU peak (control)", row.lru, false],
    ["FIFO peak", row.fifo, false],
    ["d, points", row.d, true],
    ["FIFO writes against LRU", row.write_gap, false],
  ];
  for (const [k, v, key] of pairs) plate.append(el("dt", {}, k), el("dd", key ? { class: "key" } : {}, v));
  const foot = el("p", { class: "tray-foot" }, `Claims ${row.claim_ids.join(", ")}, clean rerun`);
  tray.append(head, plate, foot);
  return tray;
}

function render(data: StudyData): void {
  const rows = data.traces;
  const byName = new Map(rows.map((r) => [r.trace, r]));
  const s = data.summary;

  $("#finding-figure").textContent = `${s.traces_at_target} of ${s.n_traces}`;
  $("#finding-text").textContent = `traces reached the registered +${s.target_points}-point target for d, FIFO minus LRU peak load, so the result is ${s.verdict}.`;
  const saved = byName.get(s.saved_trace) ?? rows[0];
  $("#saved-tray").replaceChildren(trayLabel(saved, "saved"));

  // Claim list in the evidence disclosure.
  $("#claim-list").replaceChildren(...data.claims.map((c) => {
    const li = el("li");
    li.append(el("span", { class: "cid" }, `${c.id} `), document.createTextNode(`${c.text} `), el("span", { class: "label" }, c.label));
    return li;
  }));

  // Preferences: selected and compared trace, safe when storage is denied or corrupt.
  const prefs = readPrefs(PREFS_KEY, { trace: saved.trace, compare: "" });
  let current = byName.has(prefs.trace) ? prefs.trace : saved.trace;
  let compare = byName.has(prefs.compare) && prefs.compare !== current ? prefs.compare : "";

  const list = $("#tray-list");
  const buttons = rows.map((r) => {
    const b = el("button", { type: "button", "data-trace": r.trace, "aria-pressed": "false" }) as HTMLButtonElement;
    b.append(led(r), el("span", { class: "t-name" }, r.trace), el("span", { class: "t-d" }, `d ${r.d}`));
    b.addEventListener("click", () => { playback.pause(); select(r.trace); });
    const li = el("li");
    li.append(b);
    return li;
  });
  list.replaceChildren(...buttons);

  const compareSel = $<HTMLSelectElement>("#compare");
  function fillCompare(): void {
    compareSel.replaceChildren(el("option", { value: "" }, "No comparison"), ...rows.filter((r) => r.trace !== current).map((r) => el("option", { value: r.trace }, r.trace)));
    compareSel.value = compare;
  }
  compareSel.addEventListener("change", () => { compare = compareSel.value; draw(); });

  // Chart: one row per trace, LRU ring and FIFO dot on a shared track.
  const pos = (v: string) => `${(parseFloat(v) / AXIS_MAX) * 100}%`;
  $("#chart-axis").replaceChildren(...TICKS.map((t) => { const sp = el("span", {}, `${t}%`); sp.style.left = `${(t / AXIS_MAX) * 100}%`; return sp; }));
  const chartRows = rows.map((r) => {
    const li = el("li", { class: "chart-row", "data-row": r.trace });
    const name = el("span", { class: "row-name" });
    name.append(led(r), document.createTextNode(r.trace));
    const track = el("div", { class: "row-track", role: "img", "aria-label": `LRU ${r.lru}, FIFO ${r.fifo}` });
    track.append(el("span", { class: "base" }));
    for (const t of TICKS) { const tk = el("span", { class: "tick" }); tk.style.left = `${(t / AXIS_MAX) * 100}%`; track.append(tk); }
    const lo = Math.min(parseFloat(r.lru), parseFloat(r.fifo));
    const hi = Math.max(parseFloat(r.lru), parseFloat(r.fifo));
    const span = el("span", { class: "span" });
    span.style.left = `${(lo / AXIS_MAX) * 100}%`;
    span.style.width = `${((hi - lo) / AXIS_MAX) * 100}%`;
    const ring = el("span", { class: "ring" }); ring.style.left = pos(r.lru);
    const dot = el("span", { class: "dot" }); dot.style.left = pos(r.fifo);
    track.append(span, ring, dot);
    name.append(el("span", { class: "row-d" }, `d ${r.d}`));
    li.append(name, track);
    return li;
  });
  $("#chart-rows").replaceChildren(...chartRows);

  function draw(): void {
    for (const li of buttons) {
      const b = li.firstElementChild as HTMLElement;
      b.setAttribute("aria-pressed", String(b.dataset.trace === current));
    }
    for (const li of chartRows) li.classList.toggle("current", li.dataset.row === current);
    fillCompare();
    const cols = [trayLabel(byName.get(current)!, "case")];
    if (compare) cols.push(trayLabel(byName.get(compare)!, "compare"));
    $("#sheet").replaceChildren(...cols);
    writePrefs(PREFS_KEY, { trace: current, compare });
  }
  function select(name: string): void {
    current = name;
    if (compare === current) compare = "";
    draw();
  }

  // Playback: user-started, finite, pausable, paused on hidden tabs, skipped under reduced motion.
  const playBtn = $<HTMLButtonElement>("#play");
  const playState = $("#playstate");
  let playing = false;
  const playback = new Playback(rows.length, 1400, (i) => select(rows[i].trace), (st) => {
    playing = st === "playing";
    playState.textContent = st === "playing" ? "Playing" : st === "paused" ? "Paused" : "Done";
    playBtn.textContent = st === "playing" ? "Pause" : st === "done" ? "Play again" : "Play";
  });
  playBtn.addEventListener("click", () => {
    if (playing) { playback.pause(); return; }
    if (playBtn.textContent === "Play again") playback.reset();
    playback.play();
  });
  function applyMotion(): void {
    playBtn.hidden = reducedMotion.matches;
    playState.hidden = reducedMotion.matches;
    $("#motion-note").hidden = !reducedMotion.matches;
    if (reducedMotion.matches) playback.pause();
  }
  reducedMotion.addEventListener("change", applyMotion);
  applyMotion();

  // Export: a trace card with provenance, checked by website/tools/check_export.py.
  $("#export").addEventListener("click", () => {
    const sel = byName.get(current)!;
    const cmp = compare ? byName.get(compare)! : null;
    const ids = [...new Set([...sel.claim_ids, ...(cmp ? cmp.claim_ids : [])])].sort();
    const file = `trace-card-${sel.trace}${cmp ? "-vs-" + cmp.trace : ""}.json`;
    downloadJson(file, { kind: "trace-card", selected: sel, compare: cmp }, data, ids);
    $("#export-note").textContent = `Saved ${file}. Check it with python3 website/tools/check_export.py ${file}`;
  });

  draw();
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

$("#retry").addEventListener("click", () => void start());
void start();
