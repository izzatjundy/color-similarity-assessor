"""Whole-image color distances.

Every image is first reduced to a Signature in one color space (a pixel sample, a
palette and a histogram); every metric then compares two signatures. Lower = more
similar. Metrics:

  mean_std      sqrt(|d mean|^2 + |d std|^2) of the pixels (the naive baseline)
  hist          1 - histogram intersection of 8x8x8 color histograms (Swain & Ballard 1991)
  palette_emd   Earth Mover's Distance between k-means palettes, with the color space's
                own pixel distance as ground distance (Rubner et al. 2000)
  palette_emd_de2000   same, but CIELAB with CIEDE2000 as ground distance
  sliced_w      sliced Wasserstein-1 distance between the full pixel distributions
  tone / chroma / hue  separate OkLab components (see `component_features`)
"""

from dataclasses import dataclass

import numpy as np
from scipy.cluster.vq import kmeans2
from scipy.optimize import linprog

from .spaces import convert, ciede2000, HIST_RANGES

N_SAMPLE = 4096
PALETTE_K = 8
HIST_BINS = 8
N_DIRECTIONS = 64


@dataclass
class Signature:
    space: str
    pixels: np.ndarray    # (N_SAMPLE, 3) random pixel sample, same size for every image
    palette: np.ndarray   # (k, 3) cluster centres
    weights: np.ndarray   # (k,) share of pixels in each cluster, sums to 1
    hist: np.ndarray      # (HIST_BINS**3,) normalised histogram


def signature(rgb: np.ndarray, space: str, seed: int = 0) -> Signature:
    px_all = convert(rgb, space).reshape(-1, 3)
    rng = np.random.default_rng(seed)
    px = px_all[rng.choice(len(px_all), N_SAMPLE, replace=len(px_all) < N_SAMPLE)]

    centres, labels = kmeans2(px, PALETTE_K, minit="++", seed=seed, iter=25)
    counts = np.bincount(labels, minlength=PALETTE_K).astype(float)
    keep = counts > 0
    weights = counts[keep] / counts.sum()

    hist, _ = np.histogramdd(px_all, bins=HIST_BINS, range=HIST_RANGES[space])
    hist = hist.ravel() / hist.sum()
    return Signature(space, px, centres[keep], weights, hist)


# ---------- metrics ----------

def mean_std(s1: Signature, s2: Signature) -> float:
    dm = s1.pixels.mean(0) - s2.pixels.mean(0)
    ds = s1.pixels.std(0) - s2.pixels.std(0)
    return float(np.sqrt(dm @ dm + ds @ ds))


def hist_intersection(s1: Signature, s2: Signature) -> float:
    return float(1.0 - np.minimum(s1.hist, s2.hist).sum())


def emd(w1, w2, cost) -> float:
    """Earth Mover's Distance between two weighted point sets (both weights sum to 1)."""
    n, m = len(w1), len(w2)
    A_eq = np.zeros((n + m, n * m))
    for i in range(n):
        A_eq[i, i * m:(i + 1) * m] = 1
    for j in range(m):
        A_eq[n + j, j::m] = 1
    res = linprog(cost.ravel(), A_eq=A_eq, b_eq=np.concatenate([w1, w2]),
                  bounds=(0, None), method="highs")
    return float(res.fun)


def palette_emd(s1: Signature, s2: Signature) -> float:
    cost = np.linalg.norm(s1.palette[:, None, :] - s2.palette[None, :, :], axis=-1)
    return emd(s1.weights, s2.weights, cost)


def palette_emd_de2000(s1: Signature, s2: Signature) -> float:
    assert s1.space == "cielab", "CIEDE2000 needs CIELAB signatures"
    cost = ciede2000(s1.palette[:, None, :], s2.palette[None, :, :])
    return emd(s1.weights, s2.weights, cost)


_DIRS = np.random.default_rng(12345).normal(size=(N_DIRECTIONS, 3))
_DIRS /= np.linalg.norm(_DIRS, axis=1, keepdims=True)


def sliced_w(s1: Signature, s2: Signature) -> float:
    p1 = np.sort(s1.pixels @ _DIRS.T, axis=0)
    p2 = np.sort(s2.pixels @ _DIRS.T, axis=0)
    return float(np.abs(p1 - p2).mean())


METRICS = {
    "mean_std": mean_std,
    "hist": hist_intersection,
    "palette_emd": palette_emd,
    "sliced_w": sliced_w,
}


# ---------- interpretable components (OkLab) ----------

def _w1_1d(x, y):
    return float(np.abs(np.sort(x) - np.sort(y)).mean())


def _hue_hist(px, bins=36):
    C = np.hypot(px[:, 1], px[:, 2])
    h = np.degrees(np.arctan2(px[:, 2], px[:, 1])) % 360
    hist, _ = np.histogram(h, bins=bins, range=(0, 360), weights=C)
    total = hist.sum()
    return hist / total if total > 0 else np.full(bins, 1 / bins)


def _circular_w1(p, q):
    """Wasserstein-1 between two histograms on a circle, in units of bins."""
    d = np.cumsum(p - q)
    return float(np.abs(d - np.median(d)).sum())


def component_features(s1: Signature, s2: Signature) -> dict:
    """Separate tone, colorfulness and hue distances between two OkLab signatures.

    hue is the chroma-weighted hue distribution distance (in degrees / 180), scaled by the
    smaller of the two mean chromas: hue differences matter only as far as both images
    are actually colorful.
    """
    assert s1.space == "oklab"
    a, b = s1.pixels, s2.pixels
    Ca, Cb = np.hypot(a[:, 1], a[:, 2]), np.hypot(b[:, 1], b[:, 2])
    hue_deg = _circular_w1(_hue_hist(a), _hue_hist(b)) * 10.0
    return {
        "tone": _w1_1d(a[:, 0], b[:, 0]),
        "chroma": _w1_1d(Ca, Cb),
        "hue": hue_deg / 180.0 * min(Ca.mean(), Cb.mean()),
    }
