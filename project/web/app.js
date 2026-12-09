"use strict";

const state = {
  images: { source: null, target: null, result: null },
  method: "meanstd",
  strength: 1,
  channels: [true, true, true],
  tau: 0.15,
  show: { source: true, target: true, result: false },
  inflight: null,
};

const $ = (sel, root = document) => root.querySelector(sel);
const panel = (slot) => $(`.panel[data-slot="${slot}"]`);
const statusEl = $("#status");

function setStatus(msg, isErr = false) {
  statusEl.textContent = msg || "";
  statusEl.classList.toggle("err", isErr);
}

// ---------- OkLab -> sRGB (for swatches and the hue ring) ----------
function oklabToSrgb(L, a, b) {
  const l_ = L + 0.3963377774 * a + 0.2158037573 * b;
  const m_ = L - 0.1055613458 * a - 0.0638541728 * b;
  const s_ = L - 0.0894841775 * a - 1.2914855480 * b;
  const l = l_ ** 3, m = m_ ** 3, s = s_ ** 3;
  const lin = [
    4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
    -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
    -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s,
  ];
  return lin.map((c) => {
    c = Math.max(0, c);
    const v = c <= 0.0031308 ? 12.92 * c : 1.055 * c ** (1 / 2.4) - 0.055;
    return Math.round(Math.min(1, v) * 255);
  });
}
const rgbCss = ([r, g, b]) => `rgb(${r},${g},${b})`;

// ---------- API ----------
async function api(path, body, opts = {}) {
  const res = await fetch(path, {
    method: "POST",
    headers: body instanceof FormData ? undefined : { "Content-Type": "application/json" },
    body: body instanceof FormData ? body : JSON.stringify(body),
    signal: opts.signal,
  });
  if (!res.ok) {
    let detail = res.statusText;
    try { detail = (await res.json()).detail || detail; } catch {}
    throw new Error(detail);
  }
  return opts.raw ? res : res.json();
}

// ---------- Loading images ----------
async function loadFile(slot, file) {
  if (!file || !file.type.startsWith("image/")) return;
  const p = panel(slot);
  const drop = $(".drop", p);
  $("img", p).src = URL.createObjectURL(file);
  drop.classList.add("has", "busy");
  $(".name", p).textContent = file.name;
  setStatus(`Analysing ${file.name}…`);
  try {
    const fd = new FormData();
    fd.append("file", file);
    const info = await api("/api/images", fd);
    info.url = $("img", p).src;
    state.images[slot] = info;
    renderSwatch(slot);
    setStatus(`${file.name}: ${info.width}×${info.height}`);
    await refresh();
  } catch (e) {
    setStatus(`Upload failed: ${e.message}`, true);
  } finally {
    drop.classList.remove("busy");
  }
}

function setupDrop(slot) {
  const p = panel(slot);
  const drop = $(".drop", p);
  const input = $("input", p);
  input.addEventListener("change", () => loadFile(slot, input.files[0]));
  drop.addEventListener("dragover", (e) => { e.preventDefault(); drop.classList.add("over"); });
  drop.addEventListener("dragleave", () => drop.classList.remove("over"));
  drop.addEventListener("drop", (e) => {
    e.preventDefault();
    drop.classList.remove("over");
    loadFile(slot, e.dataTransfer.files[0]);
  });
}

// ---------- Transfer + assessment ----------
let refreshTimer = null;
function scheduleRefresh(delay = 90) {
  clearTimeout(refreshTimer);
  refreshTimer = setTimeout(refresh, delay);
}

async function refresh() {
  const { source, target } = state.images;
  if (!source || !target) {
    renderPlots();
    return;
  }
  if (state.inflight) state.inflight.abort();
  const ctrl = new AbortController();
  state.inflight = ctrl;
  const drop = $(".drop", panel("result"));
  drop.classList.add("busy");
  try {
    const t0 = performance.now();
    const r = await api("/api/transfer", {
      source: source.id,
      target: target.id,
      method: state.method,
      strength: state.strength,
      channels: state.channels,
      tau: state.tau,
    }, { signal: ctrl.signal });
    state.images.result = { stats: r.stats, samples: r.samples };
    const img = $("img", panel("result"));
    img.src = r.image;
    drop.classList.add("has");
    renderSwatch("result");
    renderMetrics(r.before, r.after);
    renderPlots();
    $("#export").disabled = false;
    setStatus(`Updated in ${Math.round(performance.now() - t0)} ms`);
  } catch (e) {
    if (e.name !== "AbortError") setStatus(e.message, true);
  } finally {
    if (state.inflight === ctrl) {
      state.inflight = null;
      drop.classList.remove("busy");
    }
  }
}

// ---------- Rendering ----------
function renderSwatch(slot) {
  const p = panel(slot);
  const info = state.images[slot];
  const sw = $(".swatch", p);
  if (!info) {
    $("i", sw).style.background = "transparent";
    $("span", sw).textContent = "";
    return;
  }
  const [L, a, b] = info.stats.mean;
  const [, C, h] = info.stats.mean_lch;
  $("i", sw).style.background = rgbCss(oklabToSrgb(L, a, b));
  $("span", sw).textContent =
    `mean L ${L.toFixed(3)}  C ${C.toFixed(3)}  h ${h.toFixed(0)}°  ·  σL ${info.stats.std[0].toFixed(3)}`;
}

const fmtSigned = (v, d = 3) => (v >= 0 ? "+" : "−") + Math.abs(v).toFixed(d);

const METRIC_ROWS = [
  { key: "score", label: "Score", fmt: (v) => v.toFixed(1) },
  { key: "distance", label: "Distance D", fmt: (v) => v.toFixed(4) },
  { key: "delta_e_mean", label: "ΔE of means", fmt: (v) => v.toFixed(4) },
  { key: "delta_std", label: "Δσ (spread)", fmt: (v) => v.toFixed(4) },
  { key: "dL", label: "ΔL lightness", fmt: (v) => fmtSigned(v) },
  { key: "da", label: "Δa green–red", fmt: (v) => fmtSigned(v) },
  { key: "db", label: "Δb blue–yellow", fmt: (v) => fmtSigned(v) },
  { key: "dC", label: "ΔC chroma", fmt: (v) => fmtSigned(v) },
  { key: "dh", label: "Δh hue", fmt: (v) => fmtSigned(v, 1) + "°", dim: (m) => !m.hue_reliable },
  { key: "contrast_ratio_L", label: "σL ratio (tgt/img)", fmt: (v) => (v == null ? "–" : v.toFixed(2) + "×") },
];

function renderMetrics(before, after) {
  $("#score-before").textContent = before.score.toFixed(1);
  $("#score-after").textContent = after.score.toFixed(1);
  const tbody = $("#metrics tbody");
  tbody.innerHTML = "";
  for (const row of METRIC_ROWS) {
    const tr = document.createElement("tr");
    const cells = [before, after].map((m) => {
      const td = document.createElement("td");
      td.textContent = row.fmt(m[row.key]);
      if (row.dim && row.dim(m)) {
        td.classList.add("dim");
        td.title = "Mean color is near-neutral, so its hue is unreliable";
      }
      return td;
    });
    const th = document.createElement("td");
    th.textContent = row.label;
    tr.append(th, ...cells);
    tbody.append(tr);
  }
}

function setupCanvas(canvas) {
  // Remember the logical size once: after scaling for high-DPI screens the width/height
  // attributes hold the scaled size, and re-reading them made the canvas grow on every redraw.
  if (!canvas.dataset.lw) {
    canvas.dataset.lw = canvas.getAttribute("width");
    canvas.dataset.lh = canvas.getAttribute("height");
    canvas.style.aspectRatio = `${canvas.dataset.lw} / ${canvas.dataset.lh}`;
  }
  const w = Number(canvas.dataset.lw);
  const h = Number(canvas.dataset.lh);
  const dpr = window.devicePixelRatio || 1;
  if (canvas.width !== Math.round(w * dpr)) {
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
  }
  const ctx = canvas.getContext("2d");
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, w, h);
  return { ctx, w, h };
}

const SLOTS = ["source", "target", "result"];
const MARK = { source: "S", target: "T", result: "R" };

function drawMarker(ctx, slot, x, y, r) {
  ctx.beginPath();
  if (slot === "source") ctx.arc(x, y, r, 0, Math.PI * 2);
  else if (slot === "target") ctx.rect(x - r, y - r, 2 * r, 2 * r);
  else { ctx.moveTo(x, y - r * 1.3); ctx.lineTo(x + r * 1.3, y); ctx.lineTo(x, y + r * 1.3); ctx.lineTo(x - r * 1.3, y); ctx.closePath(); }
}

function renderPlots() {
  drawAB();
  drawL();
}

function drawAB() {
  const { ctx, w, h } = setupCanvas($("#ab-plot"));
  const R = 0.32; // a, b range shown: [-R, R]
  const cx = w / 2, cy = h / 2, s = (w / 2 - 14) / R;
  const X = (a) => cx + a * s, Y = (b) => cy - b * s;

  // Hue ring for orientation.
  for (let deg = 0; deg < 360; deg += 2) {
    const t = (deg * Math.PI) / 180;
    ctx.strokeStyle = rgbCss(oklabToSrgb(0.72, 0.12 * Math.cos(t), 0.12 * Math.sin(t)));
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.arc(cx, cy, 0.3 * s, -t - 0.02, -t + (2 * Math.PI) / 180 + 0.02, false);
    ctx.stroke();
  }
  // Axes and chroma circles.
  ctx.strokeStyle = "#444";
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(14, cy); ctx.lineTo(w - 14, cy);
  ctx.moveTo(cx, 14); ctx.lineTo(cx, h - 14);
  ctx.stroke();
  for (const c of [0.1, 0.2]) {
    ctx.beginPath(); ctx.arc(cx, cy, c * s, 0, Math.PI * 2); ctx.stroke();
  }
  ctx.fillStyle = "#888";
  ctx.font = "11px system-ui";
  ctx.fillText("+a", w - 30, cy - 6);
  ctx.fillText("+b", cx + 6, 24);
  ctx.fillText("C 0.1", cx + 0.1 * s + 3, cy + 13);
  ctx.fillText("C 0.2", cx + 0.2 * s + 3, cy + 13);

  // Pixel samples.
  for (const slot of SLOTS) {
    const info = state.images[slot];
    if (!info || !state.show[slot]) continue;
    const { a, b, rgb } = info.samples;
    ctx.globalAlpha = 0.6;
    for (let i = 0; i < a.length; i++) {
      ctx.fillStyle = rgb[i];
      drawMarker(ctx, slot, X(a[i]), Y(b[i]), 1.8);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
  }
  // Means on top.
  for (const slot of SLOTS) {
    const info = state.images[slot];
    if (!info || !state.show[slot]) continue;
    const [L, a, b] = info.stats.mean;
    const x = X(a), y = Y(b);
    drawMarker(ctx, slot, x, y, 7);
    ctx.fillStyle = rgbCss(oklabToSrgb(L, a, b));
    ctx.fill();
    ctx.lineWidth = 2;
    ctx.strokeStyle = "#fff";
    ctx.stroke();
    ctx.fillStyle = "#fff";
    ctx.font = "600 11px system-ui";
    ctx.fillText(MARK[slot], x + 10, y - 8);
  }
}

function drawL() {
  const { ctx, w, h } = setupCanvas($("#l-plot"));
  const BINS = 40, pad = 10, base = h - 18;
  const dash = { source: [5, 4], target: [], result: [1.5, 3] };
  const series = [];
  for (const slot of SLOTS) {
    const info = state.images[slot];
    if (!info || !state.show[slot]) continue;
    const hist = new Array(BINS).fill(0);
    for (const L of info.samples.L) hist[Math.min(BINS - 1, Math.max(0, Math.floor(L * BINS)))]++;
    const n = info.samples.L.length;
    series.push({ slot, hist: hist.map((c) => c / n) });
  }
  const peak = Math.max(0.01, ...series.flatMap((s) => s.hist));

  // Lightness ramp along the axis.
  for (let i = 0; i < BINS; i++) {
    ctx.fillStyle = rgbCss(oklabToSrgb((i + 0.5) / BINS, 0, 0));
    ctx.fillRect(pad + ((w - 2 * pad) * i) / BINS, base + 6, (w - 2 * pad) / BINS + 0.5, 6);
  }
  for (const { slot, hist } of series) {
    ctx.strokeStyle = slot === "target" ? "#fff" : "#c8c8c8";
    ctx.lineWidth = slot === "target" ? 2 : 1.6;
    ctx.setLineDash(dash[slot]);
    ctx.beginPath();
    hist.forEach((v, i) => {
      const x = pad + ((w - 2 * pad) * (i + 0.5)) / BINS;
      const y = base - (v / peak) * (base - 10);
      i ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
    });
    ctx.stroke();
  }
  ctx.setLineDash([]);
}

// ---------- Controls ----------
function setupControls() {
  $("#method").addEventListener("click", (e) => {
    const btn = e.target.closest("button");
    if (!btn) return;
    $("#method").querySelectorAll("button").forEach((b) => b.classList.toggle("on", b === btn));
    state.method = btn.dataset.v;
    scheduleRefresh(0);
  });

  $("#channels").addEventListener("click", (e) => {
    const btn = e.target.closest("button");
    if (!btn) return;
    const i = Number(btn.dataset.i);
    state.channels[i] = !state.channels[i];
    btn.classList.toggle("on", state.channels[i]);
    scheduleRefresh(0);
  });

  const strength = $("#strength");
  strength.addEventListener("input", () => {
    state.strength = strength.value / 100;
    $("#strength-val").textContent = `${strength.value}%`;
    scheduleRefresh();
  });

  const tau = $("#tau");
  tau.addEventListener("input", () => {
    state.tau = Number(tau.value);
    $("#tau-val").textContent = state.tau.toFixed(2);
    scheduleRefresh();
  });

  $("#plot-toggles").addEventListener("change", (e) => {
    state.show[e.target.value] = e.target.checked;
    renderPlots();
  });

  $("#swap").addEventListener("click", () => {
    const { source, target } = state.images;
    state.images.source = target;
    state.images.target = source;
    for (const slot of ["source", "target"]) {
      const info = state.images[slot];
      const p = panel(slot);
      $(".drop", p).classList.toggle("has", !!info);
      $("img", p).src = info ? info.url : "";
      $(".name", p).textContent = info ? info.name : slot === "source" ? "image to adjust" : "reference look";
      renderSwatch(slot);
    }
    scheduleRefresh(0);
  });

  $("#export").addEventListener("click", async () => {
    const { source, target } = state.images;
    if (!source || !target) return;
    setStatus("Rendering full resolution…");
    try {
      const res = await api("/api/export", {
        source: source.id, target: target.id, method: state.method,
        strength: state.strength, channels: state.channels, tau: state.tau,
      }, { raw: true });
      const url = URL.createObjectURL(await res.blob());
      const a = document.createElement("a");
      a.href = url;
      a.download = `${(source.name || "image").replace(/\.[^.]+$/, "")}_matched.png`;
      a.click();
      URL.revokeObjectURL(url);
      setStatus("Exported");
    } catch (e) {
      setStatus(`Export failed: ${e.message}`, true);
    }
  });
}

setupDrop("source");
setupDrop("target");
setupControls();
renderPlots();
