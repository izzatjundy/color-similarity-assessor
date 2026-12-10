"""Paper figures and LaTeX tables, called by evaluate.py.

Figures (results/figures/*.pdf|png), sized for an IEEE two-column paper (3.5 in column,
7.16 in full width), Times-like serif at 8 pt, recessive grid, thin marks. Series are told
apart by marker and dash as well as color, so they survive grayscale print. Colors are the
first slots of the validated reference palette; plain / reference marks are grey.

  fig_representations  each OkLab representation: plain vs color-weighted (held-out), with the
                       human reference band
  fig_k_sweep          agreement vs color weight k for the main OkLab representations
  fig_stimuli          example photos in all versions (original + moods)
  fig_examples         consensus questions plain OkLab gets wrong and weighted OkLab gets right

Tables (results/tables/*.tex), for \\input in the paper:
  raters.tex, representations.tex, breakdown.tex
"""

import json
import statistics
from itertools import combinations
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

TEXT, TEXT2, GRID, BAND = "#191919", "#666666", "#e6e6e6", "#ececec"
SERIES = [  # validated palette slots 1-4, each with its own marker and dash
    {"color": "#257de0", "marker": "o", "ls": "-"},
    {"color": "#f47230", "marker": "s", "ls": "--"},
    {"color": "#00b894", "marker": "^", "ls": "-."},
    {"color": "#f2a600", "marker": "D", "ls": ":"},
]
PLAIN, WEIGHTED = "#9a9a9a", "#257de0"
COL_W, FULL_W = 3.5, 7.16

REPRESENTATIONS = [  # (key, label)
    ("mean_std", "Mean/std"),
    ("moments", "Color moments"),
    ("hist", "3-D histogram"),
    ("tonal", "Tonal ranges"),
    ("cast", "Neutral cast"),
    ("sliced_w", "Sliced Wasserstein"),
    ("palette_emd", "Palette + EMD"),
    ("components_fit", "Tone+chroma+hue (fitted)"),
]
LABEL = dict(REPRESENTATIONS)

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "legend.fontsize": 7, "text.color": TEXT, "axes.labelcolor": TEXT, "xtick.color": TEXT2,
    "ytick.color": TEXT2, "axes.edgecolor": "#bbbbbb", "axes.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42, "savefig.dpi": 300,
})


# ---------------------------------------------------------------- helpers

def _save(fig, out, stem):
    out.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(out / f"{stem}.{ext}", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def _pct_axis(ax, axis="x"):
    fmt = matplotlib.ticker.PercentFormatter(1.0, decimals=0)
    (ax.xaxis if axis == "x" else ax.yaxis).set_major_formatter(fmt)


def _human_band(ax, res, vertical):
    h = res.get("human_ceiling")
    if not h:
        return
    lo, hi = h["ci"]
    if vertical:
        ax.axvspan(lo, hi, color=BAND, zorder=0, lw=0)
        ax.axvline(h["acc"], color=TEXT2, lw=0.9, ls=(0, (4, 3)), zorder=1)
    else:
        ax.axhspan(lo, hi, color=BAND, zorder=0, lw=0)
        ax.axhline(h["acc"], color=TEXT2, lw=0.9, ls=(0, (4, 3)), zorder=1)


def pooled_heldout(res, fam):
    """Held-out agreement pooled over the leave-one-rater-out folds."""
    from evaluate import wilson
    rows = res["heldout"].get(fam)
    if not rows:
        return None
    k = sum(round(r["weighted"]["acc"] * r["weighted"]["n"]) for r in rows)
    n = sum(r["weighted"]["n"] for r in rows)
    return {"acc": k / n, "ci": wilson(k, n), "n": n, "ks": [r.get("k") for r in rows]}


def representation_rows(res):
    """One row per OkLab representation: plain (k=1, pooled) and held-out weighted."""
    rows = []
    for key, label in REPRESENTATIONS:
        plain = None if key == "components_fit" else res["plain"]["pooled"].get(f"{key}@oklab@1")
        held = pooled_heldout(res, f"{key}@oklab")
        rows.append({"key": key, "label": label, "plain": plain, "weighted": held})
    return rows


# ---------------------------------------------------------------- figures

def fig_representations(st, res, out):
    rows = representation_rows(res)
    rows.sort(key=lambda r: (r["weighted"] or r["plain"])["acc"])
    fig, ax = plt.subplots(figsize=(COL_W, 0.27 * len(rows) + 0.75))
    _human_band(ax, res, vertical=True)
    for y, r in enumerate(rows):
        p, w = r["plain"], r["weighted"]
        if r["key"] == "cast":          # independent of k: one (plain) value only
            w = None
        if p and not w:                 # k-independent rows get the interval on the plain value
            ax.plot(p["ci"], [y, y], color=PLAIN, lw=0.7, zorder=2)
        if p and w:
            ax.plot([p["acc"], w["acc"]], [y, y], color="#c8c8c8", lw=1.2, zorder=2)
        if w:
            ax.plot(w["ci"], [y, y], color=WEIGHTED, lw=0.7, zorder=2)
            ax.plot(w["acc"], y, "o", ms=5.5, color=WEIGHTED, mec="white", mew=1.0, zorder=4)
        if p:
            ax.plot(p["acc"], y, "o", ms=5.5, mfc="white", mec=PLAIN, mew=1.3, zorder=3)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r["label"] for r in rows])
    ax.set_xlim(0.5, 0.8)
    _pct_axis(ax, "x")
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    ax.set_xlabel("Agreement with human answers (all raters)")
    h = res.get("human_ceiling")
    if h:
        ax.text(h["acc"], len(rows) - 0.35, " rater vs rater", color=TEXT2, fontsize=7, va="bottom", ha="center")
    handles = [
        matplotlib.lines.Line2D([], [], marker="o", ls="", mfc="white", mec=PLAIN, mew=1.3, ms=5.5, label="Plain OkLab ($k=1$)"),
        matplotlib.lines.Line2D([], [], marker="o", ls="", color=WEIGHTED, ms=5.5, label="Color-weighted (held out)"),
        matplotlib.patches.Patch(color=BAND, label="Rater vs rater (95% CI)"),
    ]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.42, -0.2), ncol=2,
              frameon=False, columnspacing=1.2, handletextpad=0.4)
    _save(fig, out, "fig_representations")


def fig_k_sweep(st, res, out):
    curves = res["curves"]
    show = [("sliced_w", "Sliced Wasserstein"), ("palette_emd", "Palette + EMD"),
            ("mean_std", "Mean/std"), ("tonal", "Tonal ranges")]
    ks = sorted(float(k) for k in curves["sliced_w@oklab"])
    fig, ax = plt.subplots(figsize=(COL_W, 2.4))
    _human_band(ax, res, vertical=False)
    ends = []
    for (m, label), style in zip(show, SERIES):
        y = [curves[f"{m}@oklab"][f"{k:g}"]["acc"] for k in ks]
        ax.plot(ks, y, color=style["color"], ls=style["ls"], marker=style["marker"], ms=3.2, lw=1.4,
                label=label, zorder=3)
        ends.append((y[-1], label))
    cast = curves["cast@oklab"][f"{ks[0]:g}"]["acc"]
    ax.axhline(cast, color="#555555", lw=1.0, ls=(0, (1, 2)), zorder=2)
    ax.text(ks[-1], cast - 0.003, "neutral cast (no weight needed)", color=TEXT2, fontsize=6.5,
            va="top", ha="right")
    h = res.get("human_ceiling")
    if h:
        ax.text(ks[0], h["ci"][1] + 0.003, "rater vs rater", color=TEXT2, fontsize=6.5, va="bottom")
    ax.set_xscale("log")
    ax.set_xticks(ks)
    ax.set_xticklabels([f"{k:g}" for k in ks])
    ax.minorticks_off()
    ax.set_xlabel("Color weight $k$ in $(L, k\\,a, k\\,b)$")
    ax.set_ylabel("Agreement (all raters, in-sample)")
    _pct_axis(ax, "y")
    ax.grid(color=GRID, lw=0.6, zorder=0)
    ax.legend(loc="lower right", frameon=False)
    _save(fig, out, "fig_k_sweep")


def fig_stimuli(st, res, out, images=("kodim03", "kodim14", "kodim23")):
    from evaluate import load_image
    study = json.loads((Path(__file__).resolve().parent.parent / "ratings" / "triplets.json").read_text())
    versions = study["versions"]
    fig, axes = plt.subplots(len(images), len(versions), figsize=(FULL_W, 0.62 * len(images) + 0.25))
    for r, name in enumerate(images):
        for c, v in enumerate(versions):
            ax = axes[r, c]
            img = Image.fromarray(np.round(load_image(f"{v}/{name}") * 255).astype(np.uint8))
            img.thumbnail((300, 200))
            ax.imshow(img)
            ax.set_xticks([]); ax.set_yticks([])
            for s in ax.spines.values():
                s.set_visible(False)
            if r == 0:
                ax.set_title(v.replace("_", " "), fontsize=7, color=TEXT)
    fig.tight_layout(h_pad=0.25, w_pad=0.15)
    _save(fig, out, "fig_stimuli")


def fig_examples(st, res, out, n=3):
    """Consensus questions plain OkLab gets wrong and color-weighted OkLab gets right."""
    if "consensus" not in res["plain"]:
        return
    from evaluate import load_image
    cons = st.answers("consensus")
    k = res["k_pooled"]["sliced_w@oklab"]
    plain, weighted = "sliced_w@oklab@1", f"sliced_w@oklab@{k}"
    cands = [i for i, c in sorted(cons.items())
             if st.says_b[plain][i] != (c == "b") and st.says_b[weighted][i] == (c == "b")]
    picks, seen = [], set()
    for i in cands:                      # prefer one example per question type
        if st.triplets[i]["type"] not in seen:
            picks.append(i); seen.add(st.triplets[i]["type"])
    picks = (picks + [i for i in cands if i not in picks])[:n]
    if not picks:
        return
    fig, axes = plt.subplots(len(picks), 3, figsize=(COL_W, 0.86 * len(picks) + 0.25))
    axes = np.atleast_2d(axes)
    heads = ["Reference", "Raters' choice", "Other option"]
    for r, i in enumerate(picks):
        t = st.triplets[i]
        chosen, other = t[cons[i]], t["c" if cons[i] == "b" else "b"]
        for c, item in enumerate((t["a"], chosen, other)):
            ax = axes[r, c]
            img = Image.fromarray(np.round(load_image(item) * 255).astype(np.uint8))
            img.thumbnail((360, 240))
            canvas = Image.new("RGB", (360, 240), (255, 255, 255))
            canvas.paste(img, ((360 - img.width) // 2, (240 - img.height) // 2))
            ax.imshow(canvas)
            ax.set_xticks([]); ax.set_yticks([])
            for s in ax.spines.values():
                s.set_visible(False)
            if r == 0:
                ax.set_title(heads[c], color=TEXT)
            ax.set_xlabel(item.split("/")[0].replace("_", " "), color=TEXT2, fontsize=6.5, labelpad=1)
    fig.tight_layout(h_pad=0.4, w_pad=0.3)
    _save(fig, out, "fig_examples")


# ---------------------------------------------------------------- tables

def _p(s):
    return f"{100 * s['acc']:.1f}\\%"


def _ci(s):
    return f"[{100 * s['ci'][0]:.0f}, {100 * s['ci'][1]:.0f}]"


RATER_ORDER = ["izzat"]   # the author first (R1); others follow alphabetically
ROLE = {"colorist": "Colorist", "photographer": "Photographer", "designer": "Designer",
        "other_creative": "Other creative", "none": "None"}


def table_raters(st, res, out):
    names = RATER_ORDER + sorted(n for n in st.names if n not in RATER_ORDER)
    names = [n for n in names if n in st.names]
    L = ["\\begin{tabular}{@{}llrrrr@{}}", "\\toprule",
         "Rater & Background & Years & Self-cons. & Median time & Agree w/ others \\\\", "\\midrule"]
    for idx, n in enumerate(names, 1):
        h = res["humans"][n]
        ms = statistics.median(a["ms"] for a in st.raters[n].values()) / 1000
        own = st.answers(n)
        agree = [own[i] == st.answers(o)[i] for o in st.names if o != n for i in own if i in st.answers(o)]
        author = " (author)" if n == "izzat" else ""
        L.append(f"R{idx}{author} & {ROLE.get(h.get('role'), '?')} & {h.get('years', '?')} & "
                 f"{_p(h['self_consistency'])} & {ms:.1f} s & {100 * np.mean(agree):.1f}\\% \\\\")
    hc = res["human_ceiling"]
    L += ["\\midrule", f"\\multicolumn{{5}}{{@{{}}l}}{{Rater vs rater, all pairs (95\\% CI {_ci(hc)})}} & {_p(hc)} \\\\",
          "\\bottomrule", "\\end{tabular}"]
    (out / "raters.tex").write_text("\n".join(L) + "\n", encoding="utf-8")


def table_representations(st, res, out):
    rows = representation_rows(res)
    L = ["\\begin{tabular}{@{}lrrr@{}}", "\\toprule",
         "Representation (OkLab) & Plain & Weighted (held out) & $k$ chosen \\\\", "\\midrule"]
    for r in rows:
        p = f"{_p(r['plain'])}" if r["plain"] else "--"
        w, ks = "--", "--"
        if r["weighted"] and r["key"] not in ("cast",):
            w = f"{_p(r['weighted'])} {_ci(r['weighted'])}"
            ks = ", ".join(sorted({f"{k:g}" for k in r["weighted"]["ks"] if k is not None}, key=float)) or "fitted"
        elif r["key"] == "cast":
            ks = "1 (no effect)"
        elif r["key"] == "hist":
            ks = "n/a"
        L.append(f"{r['label']} & {p} & {w} & {ks} \\\\")
    ref = [("sliced_w@cielab@1", "Sliced Wasserstein, CIELAB"), ("palette_emd_de2000@cielab@1", "Palette + EMD, CIEDE2000"),
           ("sliced_w@rgb@1", "Sliced Wasserstein, sRGB")]
    L += ["\\midrule", "\\multicolumn{4}{@{}l}{\\textit{Reference: other color spaces (plain)}} \\\\"]
    for key, label in ref:
        L.append(f"{label} & {_p(res['plain']['pooled'][key])} & & \\\\")
    hc = res["human_ceiling"]
    L += ["\\midrule", f"Rater vs rater & \\multicolumn{{2}}{{r}}{{{_p(hc)} {_ci(hc)}}} & \\\\",
          "\\bottomrule", "\\end{tabular}"]
    (out / "representations.tex").write_text("\n".join(L) + "\n", encoding="utf-8")


def table_breakdown(st, res, out):
    groups = list(res["breakdown"])
    names = {"cross_mood": "Same mood", "same_image": "Same photo", "random": "Random",
             "easy (fast)": "Easy", "hard (slow)": "Hard"}
    k = res["k_pooled"]["sliced_w@oklab"]
    rows = [("sliced_w@oklab@1", "Sliced W., plain"), (f"sliced_w@oklab@{k}", f"Sliced W., $k={k}$"),
            ("humans", "Rater vs rater")]
    L = ["\\begin{tabular}{@{}l" + "r" * len(groups) + "@{}}", "\\toprule",
         " & " + " & ".join(names.get(g, g) for g in groups) + " \\\\", "\\midrule"]
    for key, label in rows:
        L.append(label + " & " + " & ".join(f"{100 * res['breakdown'][g][key]['acc']:.1f}" for g in groups) + " \\\\")
    L.append("Answers ($n$) & " + " & ".join(str(res["breakdown"][g][rows[0][0]]["n"]) for g in groups) + " \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    (out / "breakdown.tex").write_text("\n".join(L) + "\n", encoding="utf-8")


def make_all(st, res, out: Path):
    for old in ("fig_plain_metrics", "fig_chroma_weight"):     # earlier space-comparison figures
        for ext in ("pdf", "png"):
            (out / f"{old}.{ext}").unlink(missing_ok=True)
    fig_representations(st, res, out)
    fig_k_sweep(st, res, out)
    fig_stimuli(st, res, out)
    fig_examples(st, res, out)
    tables = out.parent / "tables"
    tables.mkdir(exist_ok=True)
    if len(st.names) > 1:
        table_raters(st, res, tables)
        table_representations(st, res, tables)
        table_breakdown(st, res, tables)
    print(f"figures -> {out}, tables -> {tables}")
