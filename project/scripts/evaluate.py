"""Score every metric against the "which is closer?" answers and produce the paper's
tables and figures.

Usage (from project/):  python scripts/evaluate.py

A metric answers a question by picking whichever of B and C is at the smaller distance
from A. Agreement = share of (non-tie) human answers it matches.

Analyses
  A. Plain metrics (each space as defined) vs each rater, pooled answers, and the
     consensus set (questions where all raters gave the same answer). Human reference
     lines: inter-rater agreement and self-consistency on repeated questions.
  B. Chroma weight k: each opponent space is used as (L, k*a, k*b); CIEDE2000 uses its
     lightness factor kL for the same purpose. Held-out protocol: k is chosen on one
     rater and scored on the other (both directions), so no reported number is tuned
     on the answers it is scored on.
  C. Sensitivity curve: agreement on the consensus set for every k (in-sample, used to
     show the shape of the effect, not as a headline number).
  D. Breakdown by question type and by difficulty (slow vs fast answers).
  E. Paired comparisons on the consensus set (exact McNemar test).

Outputs: results/evaluation.json, results/summary.md, results/distances.csv,
         results/figures/*.pdf|png
"""

import csv
import json
import pickle
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.optimize import minimize
from scipy.stats import binomtest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from colorsim.spaces import SPACES, convert  # noqa: E402
from colorsim.similarity import (METRICS, OPPONENT_METRICS, signature,  # noqa: E402
                                 palette_emd_de2000, component_features)

ALL_METRICS = {**METRICS, **OPPONENT_METRICS}

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "cache" / "signatures_v2.pkl"
PAIR_CACHE = ROOT / "data" / "cache" / "pair_distances.pkl"
# Bump when a metric's definition changes, so cached pair distances are recomputed.
PAIR_CACHE_VERSION = 3
OUT = ROOT / "results"
KS = [1, 1.5, 2, 3, 4, 6, 8, 12]
WEIGHTED_SPACES = ("cielab", "oklab")
SWEEP_METRICS = ("mean_std", "moments", "tonal", "cast", "sliced_w", "palette_emd")
COMPONENTS = ("tone", "chroma", "hue")
CONSENSUS_SHARE = 0.75   # a question is "consensus" when at least this share of raters agree

LABEL = {
    "mean_std": "Mean/std", "moments": "Color moments", "tonal": "Tonal ranges",
    "cast": "Neutral cast", "hist": "Histogram int.", "palette_emd": "Palette EMD",
    "sliced_w": "Sliced Wasserstein", "palette_emd_de2000": "Palette EMD (CIEDE2000)",
    "tone": "Tone only", "chroma": "Chroma only", "hue": "Hue only",
    "components_fit": "Tone+chroma+hue (fitted)",
}
SPACE_LABEL = {"rgb": "RGB", "cielab": "CIELAB", "oklab": "OkLab"}


# ---------------------------------------------------------------- data

def image_path(item):
    version, name = item.split("/")
    return ROOT / "data" / ("kodak" if version == "original" else f"moods/{version}") / f"{name}.png"


def load_image(item):
    return np.asarray(Image.open(image_path(item)).convert("RGB"), dtype=np.float64) / 255.0


def load_signatures(items):
    """Signatures for every image, space and chroma weight: sigs[item][(space, k)]."""
    sigs = pickle.loads(CACHE.read_bytes()) if CACHE.is_file() else {}
    wanted = [("rgb", 1)] + [(sp, k) for sp in WEIGHTED_SPACES for k in KS]
    todo = [i for i in items if not all(w in sigs.get(i, {}) for w in wanted)]
    for n, item in enumerate(todo, 1):
        rgb = load_image(item)
        conv = {sp: convert(rgb, sp) for sp in SPACES}
        sigs[item] = {(sp, k): signature(rgb, sp, k, converted=conv[sp]) for sp, k in wanted}
        if n % 25 == 0 or n == len(todo):
            print(f"  signatures {n}/{len(todo)}")
    if todo:
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_bytes(pickle.dumps(sigs))
    return sigs


def pair_distances(s1, s2):
    """All metric distances for one image pair. Keys: 'metric@space@k'."""
    d = {}
    for m, f in METRICS.items():
        d[f"{m}@rgb@1"] = f(s1[("rgb", 1)], s2[("rgb", 1)])
    for sp in WEIGHTED_SPACES:
        d[f"hist@{sp}@1"] = METRICS["hist"](s1[(sp, 1)], s2[(sp, 1)])
        for k in KS:
            for m in SWEEP_METRICS:
                d[f"{m}@{sp}@{k}"] = ALL_METRICS[m](s1[(sp, k)], s2[(sp, k)])
    for k in KS:
        d[f"palette_emd_de2000@cielab@{k}"] = palette_emd_de2000(s1[("cielab", 1)], s2[("cielab", 1)], kL=k)
    for c, v in component_features(s1[("oklab", 1)], s2[("oklab", 1)]).items():
        d[f"{c}@oklab@1"] = v
    return d


def load_ratings(triplets):
    """raters[name] = {triplet_id: {'choice', 'ms'}}, keeping each rater's latest answer."""
    raters = {}
    for path in sorted((ROOT / "ratings").glob("*.jsonl")):
        latest = {}
        for line in path.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if r["triplet"] in triplets:
                    latest[r["triplet"]] = {"choice": r["choice"], "ms": r["ms"]}
        # Only complete sessions count: a rater still in progress (or who stopped early)
        # would otherwise enter the analysis with a partial, unbalanced set of answers.
        if len(latest) == len(triplets):
            raters[path.stem] = latest
        elif latest:
            print(f"  skipping {path.stem}: {len(latest)}/{len(triplets)} answers (incomplete)")
    return raters


# ---------------------------------------------------------------- statistics

def wilson(k, n, z=1.96):
    if n == 0:
        return [float("nan"), float("nan")]
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [centre - half, centre + half]


def score(correct):
    correct = np.asarray(correct, dtype=bool)
    k, n = int(correct.sum()), len(correct)
    return {"acc": k / n if n else float("nan"), "ci": wilson(k, n), "n": n}


def mcnemar(correct_x, correct_y):
    """Exact McNemar test on paired right/wrong outcomes."""
    x, y = np.asarray(correct_x, bool), np.asarray(correct_y, bool)
    only_x, only_y = int((x & ~y).sum()), int((~x & y).sum())
    p = binomtest(only_x, only_x + only_y, 0.5).pvalue if only_x + only_y else 1.0
    return {"only_first_right": only_x, "only_second_right": only_y, "p": float(p)}


def fit_weights(X, y):
    """Non-negative logistic weights: P(choose b) = sigmoid(w . (f(a,c) - f(a,b)))."""
    def nll(w):
        z = X @ w
        return float(np.sum(np.logaddexp(0, -z) * y + np.logaddexp(0, z) * (1 - y))) + 1e-3 * w @ w
    return minimize(nll, np.ones(X.shape[1]), method="L-BFGS-B", bounds=[(0, None)] * X.shape[1]).x


# ---------------------------------------------------------------- main analysis

class Study:
    def __init__(self):
        study = json.loads((ROOT / "ratings" / "triplets.json").read_text())
        self.triplets = {t["id"]: t for t in study["triplets"]}
        self.main_ids = [i for i, t in self.triplets.items() if t["type"] != "repeat"]
        items = sorted({t[k] for t in self.triplets.values() for k in "abc"})
        print(f"{len(self.triplets)} questions, {len(items)} distinct images")
        sigs = load_signatures(items)

        cache = {}
        if PAIR_CACHE.is_file():
            stored = pickle.loads(PAIR_CACHE.read_bytes())
            if stored.get("version") == PAIR_CACHE_VERSION:
                cache = stored["pairs"]
        needed = {tuple(sorted((t["a"], t[s]))) for t in self.triplets.values() for s in "bc"}
        todo = [p for p in needed if p not in cache]
        if todo:
            print(f"  computing distances for {len(todo)} image pairs…")
            for key in todo:
                cache[key] = pair_distances(sigs[key[0]], sigs[key[1]])
            PAIR_CACHE.write_bytes(pickle.dumps({"version": PAIR_CACHE_VERSION, "pairs": cache}))
        for t in self.triplets.values():
            for side in "bc":
                t[f"d_{side}"] = cache[tuple(sorted((t["a"], t[side])))]
        self.metrics = list(next(iter(self.triplets.values()))["d_b"])
        # True where the metric says B is closer.
        self.says_b = {m: {i: t["d_b"][m] < t["d_c"][m] for i, t in self.triplets.items()}
                       for m in self.metrics}

        self.raters = load_ratings(self.triplets)
        self.names = sorted(self.raters)
        self.profiles = {}
        for n in self.names:
            f = ROOT / "ratings" / f"{n}.profile.json"
            self.profiles[n] = json.loads(f.read_text()) if f.is_file() else {}

    # answers ------------------------------------------------------------
    def answers(self, who):
        """{triplet_id: 'b'|'c'} for one rater, or 'consensus': questions where at least
        CONSENSUS_SHARE of the (non-tie) answers agree, with at least two answers."""
        if who == "consensus":
            out = {}
            for i in self.main_ids:
                ch = [c for n in self.names if (c := self.raters[n].get(i, {}).get("choice")) in ("b", "c")]
                if len(ch) >= 2:
                    top = max(("b", "c"), key=ch.count)
                    if ch.count(top) / len(ch) >= CONSENSUS_SHARE:
                        out[i] = top
            return out
        return {i: a["choice"] for i, a in self.raters[who].items()
                if a["choice"] in ("b", "c") and i in self.main_ids}

    def majority_of_others(self, rater):
        """{triplet_id: majority answer of all other raters}, ties in the vote left out."""
        out = {}
        for i in self.main_ids:
            ch = [c for n in self.names if n != rater
                  and (c := self.raters[n].get(i, {}).get("choice")) in ("b", "c")]
            if ch and ch.count("b") != ch.count("c"):
                out[i] = max(("b", "c"), key=ch.count)
        return out

    def human_vs_others(self, keep=lambda i: True):
        """Human reference: agreement between two raters, pooled over every pair of raters
        and every question both answered. This is on the same footing as a metric's score
        (metric vs one rater, on all of that rater's questions).

        Agreement with the *majority* of the other raters is not used: with an even number
        of others, tied votes are dropped, which removes the hardest questions and inflates
        the reference."""
        correct = []
        for x, y in combinations(self.names, 2):
            ax, ay = self.answers(x), self.answers(y)
            correct += [ax[i] == ay[i] for i in ax if i in ay and keep(i)]
        return score(correct)

    def pooled(self):
        return [(i, c) for n in self.names for i, c in self.answers(n).items()]

    def correct(self, metric, pairs):
        return [self.says_b[metric][i] == (c == "b") for i, c in pairs]

    def acc(self, metric, pairs):
        return score(self.correct(metric, pairs))

    # components -----------------------------------------------------------
    def comp_X(self, ids):
        return np.array([[self.triplets[i]["d_c"][f"{c}@oklab@1"] - self.triplets[i]["d_b"][f"{c}@oklab@1"]
                          for c in COMPONENTS] for i in ids])

    def comp_cv_correct(self, pairs, seed=0):
        ids = [i for i, _ in pairs]
        X = self.comp_X(ids)
        X = X / (X.std(axis=0) + 1e-12)
        y = np.array([c == "b" for _, c in pairs], dtype=float)
        fold = np.random.default_rng(seed).permutation(len(ids)) % 2
        pred = np.zeros(len(ids), dtype=bool)
        for f in (0, 1):
            w = fit_weights(X[fold != f], y[fold != f])
            pred[fold == f] = X[fold == f] @ w > 0
        return list(pred == (y == 1))

    def comp_transfer_correct(self, train_pairs, test_pairs):
        Xtr = self.comp_X([i for i, _ in train_pairs])
        s = Xtr.std(axis=0) + 1e-12
        w = fit_weights(Xtr / s, np.array([c == "b" for _, c in train_pairs], dtype=float))
        Xte = self.comp_X([i for i, _ in test_pairs]) / s
        return list((Xte @ w > 0) == np.array([c == "b" for _, c in test_pairs]))

    # difficulty -----------------------------------------------------------
    def difficulty(self):
        """Per question: mean over raters of response time / that rater's median time."""
        rel = {}
        for n in self.names:
            med = np.median([a["ms"] for a in self.raters[n].values()])
            for i, a in self.raters[n].items():
                rel.setdefault(i, []).append(a["ms"] / med)
        return {i: float(np.mean(v)) for i, v in rel.items()}


def family(metric):
    m, sp, k = metric.split("@")
    return f"{m}@{sp}", float(k)


def run(st: Study):
    res = {"raters": st.names}
    plain = [m for m in st.metrics if family(m)[1] == 1]
    sweep_fams = [f"{m}@{sp}" for sp in WEIGHTED_SPACES for m in SWEEP_METRICS] + ["palette_emd_de2000@cielab"]
    targets = {n: list(st.answers(n).items()) for n in st.names}
    if len(st.names) > 1:
        targets["pooled"] = st.pooled()
        targets["consensus"] = list(st.answers("consensus").items())

    # Humans
    humans = {}
    for n in st.names:
        r = st.raters[n]
        reps = [(r[i]["choice"], r.get(st.triplets[i]["repeat_of"], {}).get("choice"))
                for i in r if st.triplets[i]["type"] == "repeat"]
        reps = [(a, b) for a, b in reps if b and "tie" not in (a, b)]
        humans[n] = {"answered": len(r), "ties": sum(a["choice"] == "tie" for a in r.values()),
                     # repeats show b and c swapped, so a consistent rater gives the other letter
                     "self_consistency": score([a != b for a, b in reps])}
        humans[n]["role"] = st.profiles[n].get("role")
        humans[n]["years"] = st.profiles[n].get("years")
    pairs_ = {}
    for x, y in combinations(st.names, 2):
        ax, ay = st.answers(x), st.answers(y)
        common = [i for i in ax if i in ay]
        pairs_[f"{x}~{y}"] = score([ax[i] == ay[i] for i in common])
    res["humans"] = humans
    res["human_pairs"] = pairs_
    res["human_ceiling"] = st.human_vs_others() if len(st.names) > 1 else None

    # A. Plain metrics
    res["plain"] = {who: {m: st.acc(m, pairs) for m in plain} for who, pairs in targets.items()}
    for who, pairs in targets.items():
        res["plain"][who]["components_fit@oklab@1"] = score(st.comp_cv_correct(pairs))

    # B. Held-out chroma weight, leave-one-rater-out: k is chosen on the pooled answers of
    # every other rater and scored on the held-out rater. (With two raters: tune on one,
    # test on the other.)
    heldout = {}
    if len(st.names) > 1:
        others = {n: [(i, c) for m in st.names if m != n for i, c in st.answers(m).items()] for n in st.names}
        for fam in sweep_fams:
            rows = []
            for test in st.names:
                k_best = max(KS, key=lambda k: (st.acc(f"{fam}@{k}", others[test])["acc"], -k))
                rows.append({"tuned_on": "others", "tested_on": test, "k": k_best,
                             "plain": st.acc(f"{fam}@1", targets[test]),
                             "weighted": st.acc(f"{fam}@{k_best}", targets[test])})
            heldout[fam] = rows
        heldout["components_fit@oklab"] = [
            {"tuned_on": "others", "tested_on": test,
             "weighted": score(st.comp_transfer_correct(others[test], targets[test]))} for test in st.names]
    res["heldout"] = heldout

    # C. Sensitivity curves. Pooled answers, so they compare directly with rater-vs-rater
    # agreement (on the consensus set humans agree 100% by construction).
    curve_target = "pooled" if "pooled" in targets else st.names[0]
    res["curve_target"] = curve_target
    res["curves"] = {fam: {str(k): st.acc(f"{fam}@{k}", targets[curve_target]) for k in KS} for fam in sweep_fams}

    # Weighted configuration used for D and E: k chosen on the pooled answers (in-sample; labelled so).
    pool = targets.get("pooled", targets[st.names[0]])
    k_pool = {fam: max(KS, key=lambda k: (st.acc(f"{fam}@{k}", pool)["acc"], -k)) for fam in sweep_fams}
    res["k_pooled"] = k_pool

    # D. Breakdown by type and difficulty
    diff = st.difficulty()
    med = np.median([diff[i] for i in st.main_ids if i in diff])
    show = ["sliced_w@oklab@1", f"sliced_w@oklab@{k_pool['sliced_w@oklab']}",
            "sliced_w@cielab@1", f"sliced_w@cielab@{k_pool['sliced_w@cielab']}",
            "palette_emd_de2000@cielab@1"]
    groups = {
        "cross_mood": lambda i: st.triplets[i]["type"] == "cross_mood",
        "same_image": lambda i: st.triplets[i]["type"] == "same_image",
        "random": lambda i: st.triplets[i]["type"] == "random",
        "easy (fast)": lambda i: diff.get(i, med) <= med,
        "hard (slow)": lambda i: diff.get(i, med) > med,
    }
    res["breakdown"] = {g: {m: st.acc(m, [(i, c) for i, c in pool if f(i)]) for m in show}
                        for g, f in groups.items()}
    if len(st.names) > 1:
        for g, f in groups.items():
            res["breakdown"][g]["humans"] = st.human_vs_others(keep=f)

    # E. Paired tests on the consensus set (each question counted once), or the single rater.
    res["paired_target"] = "consensus" if "consensus" in targets else st.names[0]
    tgt = targets[res["paired_target"]]
    ok_w = f"sliced_w@oklab@{k_pool['sliced_w@oklab']}"
    lab_w = f"sliced_w@cielab@{k_pool['sliced_w@cielab']}"
    res["paired"] = {
        f"{ok_w} vs sliced_w@oklab@1": mcnemar(st.correct(ok_w, tgt), st.correct("sliced_w@oklab@1", tgt)),
        f"{ok_w} vs {lab_w}": mcnemar(st.correct(ok_w, tgt), st.correct(lab_w, tgt)),
        f"{ok_w} vs sliced_w@cielab@1": mcnemar(st.correct(ok_w, tgt), st.correct("sliced_w@cielab@1", tgt)),
        f"{ok_w} vs palette_emd_de2000@cielab@1": mcnemar(st.correct(ok_w, tgt),
                                                          st.correct("palette_emd_de2000@cielab@1", tgt)),
    }
    return res


# ---------------------------------------------------------------- reporting

def name(metric):
    m, sp, k = metric.split("@")
    s = f"{LABEL.get(m, m)} · {SPACE_LABEL.get(sp, sp)}"
    if m == "components_fit":
        return LABEL[m] + " · OkLab"
    if float(k) != 1:
        s += f" (k_L={k})" if m == "palette_emd_de2000" else f" (k={k})"
    return s


def pct(s):
    return f"{s['acc']:.1%} [{s['ci'][0]:.0%}–{s['ci'][1]:.0%}]"


def write_summary(st, res):
    L = ["# Evaluation summary", "",
         f"Raters: {', '.join(st.names)}. Agreement = share of non-tie answers a metric matches; "
         "brackets are 95% Wilson intervals.", ""]
    L += ["## Humans", ""]
    for k, v in res["humans"].items():
        who = f"{k} ({v.get('role') or 'role ?'}, {v.get('years') if v.get('years') is not None else '?'} y)"
        L.append(f"- {who}: {v['answered']} answers, {v['ties']} ties, self-consistency on repeats "
                 f"{pct(v['self_consistency'])}, n={v['self_consistency']['n']}")
    if res["human_ceiling"]:
        L.append(f"- **Human reference** (rater vs rater, pooled over all pairs): "
                 f"**{pct(res['human_ceiling'])}**, n={res['human_ceiling']['n']}")
    for k, v in res["human_pairs"].items():
        L.append(f"  - {k.replace('~', ' vs ')}: {pct(v)}")
    cols = list(res["plain"])
    L += ["", "## A. Plain metrics (each space as defined, k = 1)", "",
          "| Metric | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    order = sorted(res["plain"][cols[-1]], key=lambda m: -res["plain"][cols[-1]][m]["acc"])
    for m in order:
        L.append(f"| {name(m)} | " + " | ".join(pct(res["plain"][c][m]) for c in cols) + " |")
    n_cons = res["plain"].get("consensus", {}).get(order[0], {}).get("n")
    if n_cons:
        L.append(f"\nConsensus = the {n_cons} questions where at least {CONSENSUS_SHARE:.0%} of raters agree.")

    if res["heldout"]:
        L += ["", "## B. Held-out chroma weight (leave one rater out: k chosen on all other raters)", "",
              "| Metric | Tuned on → tested on | k | Plain (k=1) | Weighted | Gain |", "|---|---|---|---|---|---|"]
        for fam, rows in res["heldout"].items():
            for r in rows:
                if "plain" in r:
                    gain = r["weighted"]["acc"] - r["plain"]["acc"]
                    L.append(f"| {name(fam + '@1')} | {r['tuned_on']} → {r['tested_on']} | {r['k']} | "
                             f"{pct(r['plain'])} | {pct(r['weighted'])} | {gain:+.1%} |")
                else:
                    L.append(f"| {LABEL['components_fit']} · OkLab | {r['tuned_on']} → {r['tested_on']} | – | – | "
                             f"{pct(r['weighted'])} | – |")

    L += ["", f"## C. Agreement vs chroma weight k ({res['curve_target']}, in-sample sensitivity)", "",
          "| Metric | " + " | ".join(f"k={k}" for k in KS) + " |", "|---|" + "---|" * len(KS)]
    for fam, curve in res["curves"].items():
        L.append(f"| {name(fam + '@1')} | " + " | ".join(f"{curve[str(k)]['acc']:.1%}" for k in KS) + " |")

    L += ["", "## D. Breakdown (pooled answers; weighted k chosen on pooled answers, in-sample)", ""]
    groups = list(res["breakdown"])
    ms = [m for m in res["breakdown"][groups[0]] if m != "humans"]
    L += ["| Metric | " + " | ".join(groups) + " |", "|---|" + "---|" * len(groups)]
    for m in ms:
        L.append(f"| {name(m)} | " + " | ".join(f"{res['breakdown'][g][m]['acc']:.1%}" for g in groups) + " |")
    if "humans" in res["breakdown"][groups[0]]:
        L.append("| *Human reference* | " + " | ".join(f"{res['breakdown'][g]['humans']['acc']:.1%}" for g in groups) + " |")
    L.append("| n (answers) | " + " | ".join(str(res["breakdown"][g][ms[0]]["n"]) for g in groups) + " |")

    L += ["", f"## E. Paired comparisons on {res['paired_target']} (exact McNemar)", ""]
    for k, v in res["paired"].items():
        a, b = k.split(" vs ")
        L.append(f"- {name(a)} vs {name(b)}: only first right {v['only_first_right']}, "
                 f"only second right {v['only_second_right']}, p = {v['p']:.3f}")
    (OUT / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def write_csv(st):
    with open(OUT / "distances.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["triplet", "type", "a", "b", "c"] + [f"{m}|ab" for m in st.metrics] + [f"{m}|ac" for m in st.metrics])
        for i, t in st.triplets.items():
            w.writerow([i, t["type"], t["a"], t["b"], t["c"]]
                       + [t["d_b"][m] for m in st.metrics] + [t["d_c"][m] for m in st.metrics])


def main():
    sys.stdout.reconfigure(encoding="utf-8")   # the Windows console defaults to cp1252
    st = Study()
    if not st.raters:
        sys.exit("No ratings yet (ratings/*.jsonl). Open /rate.html to collect them.")
    res = run(st)
    OUT.mkdir(exist_ok=True)
    (OUT / "evaluation.json").write_text(json.dumps(res, indent=1, default=float))
    write_summary(st, res)
    write_csv(st)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import figures
    figures.make_all(st, res, OUT / "figures")
    print((OUT / "summary.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
