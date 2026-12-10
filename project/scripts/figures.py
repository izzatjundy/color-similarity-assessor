"""Paper figures, called by evaluate.py.

Style: sized for an IEEE two-column paper (3.5 in single column, 7.16 in full width),
Times-like serif at 8 pt, recessive grid, thin marks. Identity is never carried by color
alone: OkLab and CIELAB also differ in marker and dash, so figures survive grayscale print.
Colors are slots 1 and 2 of the validated reference palette; RGB / reference lines are grey.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
SPACE_STYLE = {
    "oklab": {"color": "#257de0", "marker": "o", "ls": "-", "label": "OkLab"},
    "cielab": {"color": "#f47230", "marker": "s", "ls": "--", "label": "CIELAB"},
    "rgb": {"color": "#9a9a9a", "marker": "^", "ls": ":", "label": "RGB"},
    "de2000": {"color": "#555555", "marker": "D", "ls": ":", "label": "CIELAB + CIEDE2000"},
}
COL_W, FULL_W = 3.5, 7.16

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "legend.fontsize": 7, "text.color": TEXT, "axes.labelcolor": TEXT, "xtick.color": TEXT2,
    "ytick.color": TEXT2, "axes.edgecolor": "#bbbbbb", "axes.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42, "savefig.dpi": 300,
})


def _save(fig, out, stem):
    out.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(out / f"{stem}.{ext}", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def _human_line(ax, value, horizontal, label="human reference"):
    kw = dict(color=TEXT2, lw=0.9, ls=(0, (4, 3)), zorder=1)
    if horizontal:
        ax.axhline(value, **kw)
    else:
        ax.axvline(value, **kw)
    return label


def fig_plain(st, res, out):
    """Horizontal bars: plain metrics vs human answers (pooled), colored by space."""
    target = "pooled" if "pooled" in res["plain"] else st.names[0]
    table = res["plain"][target]
    from evaluate import name  # noqa: WPS433 (shared labels)
    rows = sorted(table.items(), key=lambda kv: kv[1]["acc"])
    fig, ax = plt.subplots(figsize=(COL_W, 0.17 * len(rows) + 0.7))
    for y, (m, s) in enumerate(rows):
        sp = m.split("@")[1]
        style = SPACE_STYLE["de2000" if m.startswith("palette_emd_de2000") else sp]
        lo, hi = s["ci"]
        ax.barh(y, s["acc"] - 0.5, left=0.5, height=0.62, color=style["color"], zorder=2)
        ax.plot([lo, hi], [y, y], color=TEXT, lw=0.6, zorder=3)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([name(m).replace(" · ", ", ") for m, _ in rows])
    ax.set_xlim(0.5, 0.9)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    ax.set_xlabel("Agreement with human answers (pooled, 50% = chance)")
    pair = {"agreement": res["human_ceiling"]} if res.get("human_ceiling") else None
    if pair:
        _human_line(ax, pair["agreement"]["acc"], horizontal=False)
        ax.text(pair["agreement"]["acc"] + 0.004, len(rows) - 0.6, "human reference", color=TEXT2, fontsize=7, va="top")
    handles = [matplotlib.patches.Patch(color=SPACE_STYLE[k]["color"], label=SPACE_STYLE[k]["label"])
               for k in ("oklab", "cielab", "de2000", "rgb")]
    ax.legend(handles=handles, loc="lower right", frameon=False)
    _save(fig, out, "fig_plain_metrics")


def fig_k_sweep(st, res, out):
    """Small multiples: agreement vs chroma weight k for each metric family."""
    curves = res["curves"]
    ks = sorted(float(k) for k in next(iter(curves.values())))
    panels = [("mean_std", "Mean/std"), ("sliced_w", "Sliced Wasserstein"), ("palette_emd", "Palette EMD")]
    fig, axes = plt.subplots(1, 3, figsize=(FULL_W, 2.2), sharey=True)
    pair = {"agreement": res["human_ceiling"]} if res.get("human_ceiling") else None
    for ax, (m, title) in zip(axes, panels):
        series = [(f"{m}@oklab", SPACE_STYLE["oklab"]), (f"{m}@cielab", SPACE_STYLE["cielab"])]
        if m == "palette_emd":
            series.append(("palette_emd_de2000@cielab", SPACE_STYLE["de2000"]))
        for fam, style in series:
            y = [curves[fam][f"{k:g}" if f"{k:g}" in curves[fam] else str(k)]["acc"] for k in ks]
            ax.plot(ks, y, color=style["color"], ls=style["ls"], marker=style["marker"], ms=3.2, lw=1.4,
                    label=style["label"] + (" ($k_L$)" if "de2000" in fam else ""), zorder=3)
        if pair:
            _human_line(ax, pair["agreement"]["acc"], horizontal=True)
        ax.set_xscale("log")
        ax.set_xticks(ks)
        ax.set_xticklabels([f"{k:g}" for k in ks])
        ax.minorticks_off()
        ax.set_title(title, color=TEXT)
        ax.set_xlabel("Chroma weight $k$ (color vs lightness)")
        ax.grid(color=GRID, lw=0.6, zorder=0)
        ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    axes[0].set_ylabel(f"Agreement ({res['curve_target']})")
    if pair:
        axes[0].text(ks[0], pair["agreement"]["acc"] + 0.004, "human reference", color=TEXT2, fontsize=7, va="bottom")
    handles, labels = axes[2].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.06))
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    _save(fig, out, "fig_chroma_weight")


def fig_examples(st, res, out, n=3):
    """Consensus questions that plain OkLab gets wrong and chroma-weighted OkLab gets right."""
    if "consensus" not in res["plain"]:
        return
    cons = st.answers("consensus")
    k = res["k_pooled"]["sliced_w@oklab"]
    plain, weighted = "sliced_w@oklab@1", f"sliced_w@oklab@{k}"
    picks, seen_types = [], set()
    cands = [i for i, c in sorted(cons.items())
             if st.says_b[plain][i] != (c == "b") and st.says_b[weighted][i] == (c == "b")]
    for i in cands:                      # prefer one example per question type
        if st.triplets[i]["type"] not in seen_types:
            picks.append(i); seen_types.add(st.triplets[i]["type"])
    picks += [i for i in cands if i not in picks]
    picks = picks[:n]
    if not picks:
        return
    from evaluate import load_image
    fig, axes = plt.subplots(len(picks), 3, figsize=(COL_W, 0.86 * len(picks) + 0.25))
    axes = np.atleast_2d(axes)
    heads = ["Reference A", "Raters' choice", "Other option"]
    for r, i in enumerate(picks):
        t = st.triplets[i]
        chosen = t[cons[i]]
        other = t["c" if cons[i] == "b" else "b"]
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


def make_all(st, res, out: Path):
    fig_plain(st, res, out)
    fig_k_sweep(st, res, out)
    fig_examples(st, res, out)
    print(f"figures -> {out}")
