"""Score every metric against the "which is closer?" answers.

Usage (from project/):  python scripts/evaluate.py

A metric "answers" a question by picking whichever of B and C is at the smaller distance
from A. We report how often that agrees with:
  1. the mood label (cross_mood questions only: the same-mood image should be closer).
     This needs no human data and is an objective sanity check.
  2. each human rater, and all raters pooled (ties are left out).
Also reported: each rater's self-consistency on repeated questions, and agreement between
raters, the human ceiling a metric can hardly beat.

The OkLab components (tone, chroma, hue) are also combined by fitting non-negative
weights to human answers (logistic model, 2-fold cross-validation, so every question
is scored by weights fitted on the other half).

Outputs: results/evaluation.json, results/distances.csv
"""

import csv
import json
import pickle
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from colorsim.spaces import SPACES  # noqa: E402
from colorsim.similarity import (METRICS, signature, palette_emd_de2000,  # noqa: E402
                                 component_features)

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache" / "signatures.pkl"
COMPONENTS = ("tone", "chroma", "hue")


def image_path(item):
    version, name = item.split("/")
    return ROOT / "data" / ("kodak" if version == "original" else f"moods/{version}") / f"{name}.png"


def load_signatures(items):
    sigs = pickle.loads(CACHE.read_bytes()) if CACHE.is_file() else {}
    missing = [i for i in items if i not in sigs]
    for n, item in enumerate(missing, 1):
        rgb = np.asarray(Image.open(image_path(item)).convert("RGB"), dtype=np.float64) / 255.0
        sigs[item] = {space: signature(rgb, space) for space in SPACES}
        if n % 25 == 0 or n == len(missing):
            print(f"  signatures {n}/{len(missing)}")
    if missing:
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_bytes(pickle.dumps(sigs))
    return sigs


def all_distances(s1, s2):
    d = {f"{m}@{sp}": f(s1[sp], s2[sp]) for sp in SPACES for m, f in METRICS.items()}
    d["palette_emd@cielab_de2000"] = palette_emd_de2000(s1["cielab"], s2["cielab"])
    d.update({f"{k}@oklab": v for k, v in component_features(s1["oklab"], s2["oklab"]).items()})
    return d


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (centre - half, centre + half)


def load_ratings(triplet_ids):
    raters = {}
    for path in sorted((ROOT / "ratings").glob("*.jsonl")):
        latest = {}
        for line in path.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if r["triplet"] in triplet_ids:
                    latest[r["triplet"]] = r["choice"]
        if latest:
            raters[path.stem] = latest
    return raters


def fit_weights(X, y):
    """Non-negative logistic weights: P(choose b) = sigmoid(w . (f(a,c) - f(a,b)))."""
    def nll(w):
        z = X @ w
        return float(np.sum(np.logaddexp(0, -z) * y + np.logaddexp(0, z) * (1 - y))) + 1e-3 * w @ w
    res = minimize(nll, np.ones(X.shape[1]), method="L-BFGS-B", bounds=[(0, None)] * X.shape[1])
    return res.x


def cv_component_predictions(rows, seed=0):
    """2-fold CV predictions (True = picks b) of the fitted tone/chroma/hue combination."""
    X = np.array([[r["dist_c"][f"{k}@oklab"] - r["dist_b"][f"{k}@oklab"] for k in COMPONENTS] for r in rows])
    scale = X.std(axis=0) + 1e-12
    X = X / scale
    y = np.array([1.0 if r["label"] == "b" else 0.0 for r in rows])
    fold = np.random.default_rng(seed).permutation(len(rows)) % 2
    pred = np.zeros(len(rows), dtype=bool)
    for f in (0, 1):
        w = fit_weights(X[fold != f], y[fold != f])
        pred[fold == f] = X[fold == f] @ w > 0
    w_all = fit_weights(X, y) / scale
    return pred, dict(zip(COMPONENTS, (w_all / w_all.sum()).round(3).tolist()))


def agreement_table(rows, metric_names):
    """rows: dicts with dist_b, dist_c and label ('b'/'c'). Returns metric -> stats."""
    out = {}
    for m in metric_names:
        k = sum((r["dist_b"][m] < r["dist_c"][m]) == (r["label"] == "b") for r in rows)
        out[m] = {"acc": k / len(rows), "ci": wilson(k, len(rows)), "n": len(rows)}
    if len(rows) >= 20:
        pred, weights = cv_component_predictions(rows)
        k = int(sum(p == (r["label"] == "b") for p, r in zip(pred, rows)))
        out["components_fitted@oklab"] = {"acc": k / len(rows), "ci": wilson(k, len(rows)),
                                          "n": len(rows), "weights": weights}
    return out


def print_table(title, table):
    print(f"\n{title}")
    print(f"  {'metric':<30}{'agree':>8}   95% CI")
    for m, s in sorted(table.items(), key=lambda kv: -kv[1]["acc"]):
        extra = f"   weights {s['weights']}" if "weights" in s else ""
        print(f"  {m:<30}{s['acc']:>8.1%}   [{s['ci'][0]:.0%}, {s['ci'][1]:.0%}]  n={s['n']}{extra}")


def main():
    study = json.loads((ROOT / "ratings" / "triplets.json").read_text())
    triplets = {t["id"]: t for t in study["triplets"]}
    items = sorted({t[k] for t in triplets.values() for k in "abc"})
    print(f"{len(triplets)} questions, {len(items)} distinct images")
    sigs = load_signatures(items)

    pair_cache = {}

    def dist(x, y):
        key = tuple(sorted((x, y)))
        if key not in pair_cache:
            pair_cache[key] = all_distances(sigs[key[0]], sigs[key[1]])
        return pair_cache[key]

    for t in triplets.values():
        t["dist_b"], t["dist_c"] = dist(t["a"], t["b"]), dist(t["a"], t["c"])
    metric_names = list(next(iter(triplets.values()))["dist_b"])

    results = {}

    # 1. Objective check with the mood labels.
    mood_rows = [{**t, "label": "b" if t["same_mood"] == t["b"] else "c"}
                 for t in triplets.values() if t["type"] == "cross_mood"]
    results["mood_label"] = agreement_table(mood_rows, metric_names)
    print_table("Agreement with mood label (cross_mood questions: same mood should be closer)",
                results["mood_label"])

    # 2. Humans.
    raters = load_ratings(set(triplets))
    if not raters:
        print("\nNo ratings yet (ratings/*.jsonl). Open /rate.html to collect them.")
    human = {}
    for name, ans in raters.items():
        rows = [{**triplets[tid], "label": c} for tid, c in ans.items()
                if c != "tie" and triplets[tid]["type"] != "repeat"]
        reps = [(ans[tid], ans.get(triplets[tid]["repeat_of"])) for tid in ans
                if triplets[tid]["type"] == "repeat"]
        reps = [(r, o) for r, o in reps if o and "tie" not in (r, o)]
        # A repeat shows b and c swapped, so a consistent rater gives the opposite letter.
        consistent = sum(r != o for r, o in reps)
        human[name] = {
            "answered": len(ans), "ties": sum(c == "tie" for c in ans.values()),
            "self_consistency": consistent / len(reps) if reps else None, "n_repeats": len(reps),
        }
        if rows:
            results[f"rater:{name}"] = agreement_table(rows, metric_names)
            print_table(f"Agreement with rater '{name}' ({len(rows)} non-tie answers)", results[f"rater:{name}"])

    if len(raters) > 1:
        pooled = [{**triplets[tid], "label": c} for ans in raters.values() for tid, c in ans.items()
                  if c != "tie" and triplets[tid]["type"] != "repeat"]
        results["pooled"] = agreement_table(pooled, metric_names)
        print_table(f"Agreement with all raters pooled ({len(pooled)} answers)", results["pooled"])
        names = list(raters)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a, b = raters[names[i]], raters[names[j]]
                common = [t for t in a if t in b and "tie" not in (a[t], b[t]) and triplets[t]["type"] != "repeat"]
                k = sum(a[t] == b[t] for t in common)
                human[f"{names[i]}~{names[j]}"] = {"agreement": k / len(common) if common else None,
                                                   "n": len(common)}

    if human:
        print("\nHumans")
        for k, v in human.items():
            print(f"  {k}: {v}")
    results["humans"] = human

    # Per-type breakdown for the pooled (or single) human answers.
    out_dir = ROOT / "results"
    out_dir.mkdir(exist_ok=True)
    (out_dir / "evaluation.json").write_text(json.dumps(results, indent=1, default=float))
    with open(out_dir / "distances.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["triplet", "type", "a", "b", "c"] + [f"{m}|ab" for m in metric_names] + [f"{m}|ac" for m in metric_names])
        for t in triplets.values():
            w.writerow([t["id"], t["type"], t["a"], t["b"], t["c"]]
                       + [t["dist_b"][m] for m in metric_names] + [t["dist_c"][m] for m in metric_names])
    print(f"\nWrote {out_dir / 'evaluation.json'} and distances.csv")


if __name__ == "__main__":
    main()
