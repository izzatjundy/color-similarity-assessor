"""Build the fixed list of "which is closer in color to A: B or C?" questions.

Usage (from project/):  python scripts/make_triplets.py [--seed S]
Writes ratings/triplets.json (tracked in git, so every rater sees the same questions).

Images are the 24 Kodak photos in 9 versions each (original + 8 moods), referred to as
"<version>/<kodimXX>". Question types:
  cross_mood   A and B share a mood, C has another mood; all three are different photos.
               This is the main case: same look, different content.
  same_image   A, B and C are the same photo in three different versions (only color differs).
  random       three different photos in random versions.
  repeat       a copy of an earlier question, to measure each rater's self-consistency.
"""

import argparse
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
COUNTS = {"cross_mood": 80, "same_image": 60, "random": 60}
N_REPEATS = 20


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=2026)
    args = ap.parse_args()
    rng = np.random.default_rng(args.seed)

    images = sorted(p.stem for p in (ROOT / "data" / "kodak").glob("kodim*.png"))
    moods = json.loads((ROOT / "data" / "moods" / "grades.json").read_text())
    versions = ["original"] + list(moods)

    def pick(n, pool):
        return [pool[i] for i in rng.choice(len(pool), n, replace=False)]

    triplets, seen = [], set()

    def add(kind, a, b, c, **extra):
        key = (a, frozenset((b, c)))
        if key in seen or len({a, b, c}) < 3:
            return False
        seen.add(key)
        if rng.random() < 0.5:   # do not let "B" always be the special one
            b, c = c, b
        triplets.append({"id": f"t{len(triplets) + 1:03d}", "type": kind, "a": a, "b": b, "c": c, **extra})
        return True

    while sum(t["type"] == "cross_mood" for t in triplets) < COUNTS["cross_mood"]:
        x, y, z = pick(3, images)
        m1, m2 = pick(2, versions)
        add("cross_mood", f"{m1}/{x}", f"{m1}/{y}", f"{m2}/{z}", same_mood=f"{m1}/{y}")

    while sum(t["type"] == "same_image" for t in triplets) < COUNTS["same_image"]:
        x = pick(1, images)[0]
        m1, m2, m3 = pick(3, versions)
        add("same_image", f"{m1}/{x}", f"{m2}/{x}", f"{m3}/{x}")

    while sum(t["type"] == "random" for t in triplets) < COUNTS["random"]:
        x, y, z = pick(3, images)
        add("random", *(f"{pick(1, versions)[0]}/{i}" for i in (x, y, z)))

    for t in pick(N_REPEATS, list(triplets)):
        triplets.append({"id": f"r{len(triplets) + 1:03d}", "type": "repeat", "repeat_of": t["id"],
                         "a": t["a"], "b": t["c"], "c": t["b"]})

    out = ROOT / "ratings" / "triplets.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({"seed": args.seed, "versions": versions, "triplets": triplets}, indent=1))
    print(f"{len(triplets)} questions -> {out}")


if __name__ == "__main__":
    main()
