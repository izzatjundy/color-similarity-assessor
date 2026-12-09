"""Suggest develop-slider values that make a source image look like a target.

Instead of remapping pixels directly (mean shift, Reinhard), we search for the slider
settings whose result best matches the target. The answer is a set of ordinary,
editable slider values, the same thing a colorist would produce by hand.

Look descriptor (what "matching" means here), computed per image:
  - lightness percentiles (tone curve shape)                      7 values
  - mean a, b in the image's own darkest / middle / brightest third   6 values
  - mean chroma in each of those thirds                             3 values
Using each image's own thirds (not fixed L thresholds) makes the comparison of a
dark scene with a bright scene about tonal *ranges*, not absolute brightness.

Fit: minimise the weighted squared descriptor difference plus a small penalty on slider
magnitudes (prefer the simplest edit that achieves the look), with L-BFGS-B within the
slider ranges.
"""

import numpy as np
from scipy.optimize import minimize

from .grade import Develop, apply_develop, RANGES

PERCENTILES = [2, 10, 25, 50, 75, 90, 98]
W_TONE, W_AB, W_CHROMA = 1.0, 2.0, 1.5
REG = 1e-4
SAMPLE = 20000

# Fitted variables and the scale that maps each one to roughly [-1, 1].
# Color-grading wheels are fitted as (x, y) = amount * (cos hue, sin hue), which avoids the
# wrap-around of hue angles, and converted back to hue/amount at the end.
_FIT = [("temp", 100), ("tint", 100), ("exposure", 3), ("contrast", 100),
        ("highlights", 100), ("shadows", 100), ("fade", 100), ("saturation", 100),
        ("sh_x", 100), ("sh_y", 100), ("mid_x", 100), ("mid_y", 100), ("hi_x", 100), ("hi_y", 100)]
_SCALES = np.array([s for _, s in _FIT], dtype=float)


def descriptor(lab: np.ndarray) -> np.ndarray:
    px = lab.reshape(-1, 3)
    L, a, b = px[:, 0], px[:, 1], px[:, 2]
    tone = np.percentile(L, PERCENTILES)
    t1, t2 = np.percentile(L, [33.3, 66.7])
    bands = [L <= t1, (L > t1) & (L <= t2), L > t2]
    ab, chroma = [], []
    C = np.hypot(a, b)
    for m in bands:
        if not m.any():
            m = np.ones_like(L, dtype=bool)
        ab += [a[m].mean(), b[m].mean()]
        chroma.append(C[m].mean())
    return np.concatenate([W_TONE * tone, W_AB * np.array(ab), W_CHROMA * np.array(chroma)])


def _wheel(prefix, x, y):
    amount = float(min(100.0, np.hypot(x, y)))
    hue = float(np.degrees(np.arctan2(y, x)) % 360.0) if amount > 0.5 else 0.0
    return {f"{prefix}_hue": round(hue, 1), f"{prefix}_sat": round(amount, 1)}


def _to_develop(vec: np.ndarray) -> Develop:
    v = dict(zip([n for n, _ in _FIT], vec * _SCALES))
    d = {k: float(v[k]) for k in ("temp", "tint", "exposure", "contrast", "highlights",
                                  "shadows", "fade", "saturation")}
    d.update(_wheel("sh", v["sh_x"], v["sh_y"]))
    d.update(_wheel("mid", v["mid_x"], v["mid_y"]))
    d.update(_wheel("hi", v["hi_x"], v["hi_y"]))
    return Develop.from_dict(d)


def _bounds():
    out = []
    for name, s in _FIT:
        lo, hi = RANGES.get(name, (-100, 100))
        out.append((lo / s, hi / s))
    return out


def suggest(src_lab: np.ndarray, tgt_lab: np.ndarray, seed: int = 0) -> dict:
    """Return the suggested Develop settings and how well they match."""
    rng = np.random.default_rng(seed)
    px = src_lab.reshape(-1, 3)
    if len(px) > SAMPLE:
        px = px[rng.choice(len(px), SAMPLE, replace=False)]
    target = descriptor(tgt_lab)

    def cost(z):
        out = apply_develop(px, _to_develop(z))
        diff = descriptor(out) - target
        return float(diff @ diff + REG * (z @ z))

    z0 = np.zeros(len(_FIT))
    res = minimize(cost, z0, method="L-BFGS-B", bounds=_bounds(),
                   options={"maxiter": 200, "eps": 1e-3})
    dev = _to_develop(res.x)
    d = dev.to_dict()
    for k in ("temp", "tint", "contrast", "highlights", "shadows", "fade", "saturation"):
        d[k] = round(d[k])
    d["exposure"] = round(d["exposure"], 2)
    return {
        "params": d,
        "cost_before": cost(z0),
        "cost_after": float(res.fun),
        "iterations": int(res.nit),
    }
