"use strict";

const $ = (id) => document.getElementById(id);
const BLANK_MS = 350;   // neutral grey gap between questions (avoids afterimages)

const S = {
  rater: null,
  order: [],        // triplets in this rater's order
  answers: {},      // triplet id -> latest choice
  pos: 0,           // index into order
  shownAt: 0,
  leftIs: "b",
  busy: false,
};

// ---------- seeded randomness (same order every time for the same rater) ----------
function hashStr(s) {
  let h = 2166136261;
  for (const ch of s) h = Math.imul(h ^ ch.charCodeAt(0), 16777619);
  return h >>> 0;
}
function rng(seed) {
  return () => {
    seed = (seed + 0x6d2b79f5) >>> 0;
    let t = seed;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function shuffled(arr, rand) {
  const a = arr.slice();
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

const imgUrl = (item) => `/img/${item}`;

async function getJSON(url, opts) {
  const res = await fetch(url, opts);
  if (!res.ok) {
    let msg = res.statusText;
    try { msg = (await res.json()).detail || msg; } catch {}
    throw new Error(msg);
  }
  return res.json();
}

// ---------- start ----------
$("start-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const rater = $("rater").value.trim().toLowerCase();
  const status = $("start-status");
  status.classList.remove("err");
  status.textContent = "Loading…";
  try {
    const [study, previous] = await Promise.all([
      getJSON("/api/triplets"),
      getJSON(`/api/ratings/${encodeURIComponent(rater)}`),
    ]);
    // Guard against two people picking the same name.
    if (previous.length && !confirm(
      `The name "${rater}" already has ${previous.length} answers.\n\n` +
      `OK = that is me, continue where I left off.\nCancel = pick a different name.`)) {
      status.textContent = "Please choose a different name.";
      return;
    }
    await getJSON("/api/profile", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        rater,
        role: $("role").value,
        years: Number($("years").value),
        device: $("device").value,
        filter_off: $("filter-off").checked,
        screen: `${screen.width}x${screen.height}@${window.devicePixelRatio || 1}`,
        user_agent: navigator.userAgent.slice(0, 300),
      }),
    });
    S.rater = rater;
    S.order = shuffled(study.triplets, rng(hashStr(rater)));
    for (const r of previous) S.answers[r.triplet] = r.choice;
    // rate.html?redo=ties asks the "can't tell" questions again (the newest answer counts).
    if (new URLSearchParams(location.search).get("redo") === "ties") {
      for (const [id, c] of Object.entries(S.answers)) if (c === "tie") delete S.answers[id];
    }
    const first = S.order.findIndex((t) => !(t.id in S.answers));
    if (first === -1) return finish();
    S.pos = first;
    $("start").hidden = true;
    $("trial").hidden = false;
    show();
  } catch (err) {
    status.classList.add("err");
    status.textContent = err.message;
  }
});

// ---------- trials ----------
function preload(t) {
  if (!t) return;
  for (const k of ["a", "b", "c"]) new Image().src = imgUrl(t[k]);
}

function loadImg(el, src) {
  return new Promise((resolve) => {
    el.onload = el.onerror = () => resolve();
    el.src = src;
  });
}

async function show() {
  const t = S.order[S.pos];
  const answered = Object.keys(S.answers).length;
  $("progress-text").textContent = `${answered} / ${S.order.length}`;
  $("progress-bar").style.width = `${(100 * answered) / S.order.length}%`;
  $("back").disabled = S.pos === 0;

  // Left/right placement is random but fixed per rater and question.
  S.leftIs = rng(hashStr(S.rater + t.id))() < 0.5 ? "b" : "c";
  const rightIs = S.leftIs === "b" ? "c" : "b";

  $("blank").classList.add("on");
  S.busy = true;
  const minGap = new Promise((r) => setTimeout(r, BLANK_MS));
  await Promise.all([
    loadImg($("img-a"), imgUrl(t.a)),
    loadImg($("img-left"), imgUrl(t[S.leftIs])),
    loadImg($("img-right"), imgUrl(t[rightIs])),
    minGap,
  ]);
  document.querySelectorAll(".choice").forEach((el) => el.classList.remove("picked"));
  $("blank").classList.remove("on");
  S.busy = false;
  S.shownAt = performance.now();
  preload(S.order[S.pos + 1]);
}

async function answer(side) {
  if (S.busy) return;
  S.busy = true;
  const t = S.order[S.pos];
  const choice = side === "tie" ? "tie" : side === "left" ? S.leftIs : (S.leftIs === "b" ? "c" : "b");
  if (side !== "tie") $(side === "left" ? "pick-left" : "pick-right").classList.add("picked");
  try {
    await getJSON("/api/ratings", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        rater: S.rater, triplet: t.id, choice, left: S.leftIs,
        ms: Math.round(performance.now() - S.shownAt),
      }),
    });
  } catch (err) {
    S.busy = false;
    alert(`Could not save the answer: ${err.message}`);
    return;
  }
  S.answers[t.id] = choice;
  const next = S.order.findIndex((x, i) => i > S.pos && !(x.id in S.answers));
  if (next === -1) {
    const anyLeft = S.order.findIndex((x) => !(x.id in S.answers));
    if (anyLeft === -1) return finish();
    S.pos = anyLeft;
  } else {
    S.pos = next;
  }
  show();
}

function back() {
  if (S.busy || S.pos === 0) return;
  S.pos -= 1;
  show();
}

function finish() {
  $("start").hidden = true;
  $("trial").hidden = true;
  $("done").hidden = false;
  $("done-text").textContent =
    `${Object.keys(S.answers).length} answers saved for “${S.rater}”. You can close this tab.`;
}

if (Math.min(window.innerWidth, screen.width) < 900) $("small-screen").hidden = false;

$("pick-left").addEventListener("click", () => answer("left"));
$("pick-right").addEventListener("click", () => answer("right"));
$("tie").addEventListener("click", () => answer("tie"));
$("back").addEventListener("click", back);

document.addEventListener("keydown", (e) => {
  if ($("trial").hidden || e.repeat) return;
  if (e.key === "1" || e.key === "ArrowLeft") answer("left");
  else if (e.key === "2" || e.key === "ArrowRight") answer("right");
  else if (e.key === " ") { e.preventDefault(); answer("tie"); }
  else if (e.key === "Backspace") { e.preventDefault(); back(); }
});
