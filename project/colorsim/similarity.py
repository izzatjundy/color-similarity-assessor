"""Whole-image color distances.

Every image is first reduced to a Signature in one color space (a pixel sample, a
palette and a histogram); every metric then compares two signatures. Lower = more
similar. Metrics:

  mean_std      sqrt(|d mean|^2 + |d std|^2) of the pixels (the naive baseline)
  moments       color moments: mean, std, skewness per channel (Stricker & Orengo 1995)
  tonal         mean L, a, b, chroma per tonal range (shadows / midtones / highlights)
  cast          color cast of each tonal range, measured on its less colorful pixels
  hist         1 - histogram intersection of 8x8x8 color histograms (Swain & Ballard 1991)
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
    chroma_weight: float  # k in the weighted space (L, k*a, k*b); 1 = the space as defined
    pixels: np.ndarray    # (N_SAMPLE, 3) random pixel sample, same size for every image
    palette: np.ndarray   # (k, 3) cluster centres
    weights: np.ndarray   # (k,) share of pixels in each cluster, sums to 1
    hist: np.ndarray      # (HIST_BINS**3,) normalised histogram


def weight_chroma(px: np.ndarray, k: float) -> np.ndarray:
    """Map (L, a, b) to (L, k*a, k*b): color differences count k times as much as lightness."""
    return px * np.array([1.0, k, k]) if k != 1 else px


def signature(rgb: np.ndarray, space: str, chroma_weight: float = 1.0, seed: int = 0,
              converted: np.ndarray = None) -> Signature:
    """Reduce an image to a Signature. `converted` lets callers reuse a conversion to `space`.

    chroma_weight applies to the opponent spaces (cielab, oklab) only. The histogram is
    always built on the unweighted space, since scaling an axis together with its bin
    range does not change a histogram.
    """
    if chroma_weight != 1 and space == "rgb":
        raise ValueError("chroma_weight needs a lightness/opponent space (cielab or oklab)")
    px_all = (converted if converted is not None else convert(rgb, space)).reshape(-1, 3)
    rng = np.random.default_rng(seed)
    px = px_all[rng.choice(len(px_all), N_SAMPLE, replace=len(px_all) < N_SAMPLE)]
    px_w = weight_chroma(px, chroma_weight)

    centres, labels = kmeans2(px_w, PALETTE_K, minit="++", seed=seed, iter=25)
    counts = np.bincount(labels, minlength=PALETTE_K).astype(float)
    keep = counts > 0
    weights = counts[keep] / counts.sum()

    hist, _ = np.histogramdd(px_all, bins=HIST_BINS, range=HIST_RANGES[space])
    hist = hist.ravel() / hist.sum()
    return Signature(space, chroma_weight, px_w, centres[keep], weights, hist)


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


def palette_emd_de2000(s1: Signature, s2: Signature, kL: float = 1.0) -> float:
    """Palette EMD with CIEDE2000 as ground distance. kL is CIEDE2000's own lightness
    factor (the L term is divided by kL), the formula's built-in way to weight color
    over lightness, so it plays the role of chroma_weight for this metric."""
    assert s1.space == "cielab" and s1.chroma_weight == 1 == s2.chroma_weight,         "CIEDE2000 needs unweighted CIELAB signatures"
    cost = ciede2000(s1.palette[:, None, :], s2.palette[None, :, :], kL=kL)
    return emd(s1.weights, s2.weights, cost)


_DIRS = np.random.default_rng(12345).normal(size=(N_DIRECTIONS, 3))
_DIRS /= np.linalg.norm(_DIRS, axis=1, keepdims=True)


def sliced_w(s1: Signature, s2: Signature) -> float:
    p1 = np.sort(s1.pixels @ _DIRS.T, axis=0)
    p2 = np.sort(s2.pixels @ _DIRS.T, axis=0)
    return float(np.abs(p1 - p2).mean())


def _moments(px):
    mu = px.mean(0)
    sd = px.std(0)
    skew = np.cbrt(((px - mu) ** 3).mean(0))   # Stricker & Orengo: cube root of 3rd central moment
    return np.concatenate([mu, sd, skew])


def color_moments(s1: Signature, s2: Signature) -> float:
    """Color moments (Stricker & Orengo 1995): mean, std and skewness per channel, L1 distance."""
    return float(np.abs(_moments(s1.pixels) - _moments(s2.pixels)).sum())


METRICS = {
    "mean_std": mean_std,
    "moments": color_moments,
    "hist": hist_intersection,
    "palette_emd": palette_emd,
    "sliced_w": sliced_w,
}


# ---------- tonal-range representations (lightness/opponent spaces only) ----------
# Each image is split into its own darkest, middle and brightest third of pixels (by L),
# the way a colorist thinks in shadows / midtones / highlights. Using each image's own
# thirds, rather than fixed L thresholds, compares tonal *ranges* even when one scene is
# darker than the other.

def _tonal_bands(px):
    L = px[:, 0]
    t1, t2 = np.percentile(L, [100 / 3, 200 / 3])
    return [L <= t1, (L > t1) & (L <= t2), L > t2]


def _tonal_vector(px):
    C = np.hypot(px[:, 1], px[:, 2])
    v = []
    for m in _tonal_bands(px):
        m = m if m.any() else np.ones(len(px), bool)
        v += [px[m, 0].mean(), px[m, 1].mean(), px[m, 2].mean(), C[m].mean()]
    return np.array(v)


def tonal_ranges(s1: Signature, s2: Signature) -> float:
    """R6: mean lightness, mean a, mean b and mean chroma in shadows, midtones and highlights."""
    return float(np.linalg.norm(_tonal_vector(s1.pixels) - _tonal_vector(s2.pixels)))


def _cast_vector(px):
    C = np.hypot(px[:, 1], px[:, 2])
    v = []
    for m in _tonal_bands(px):
        m = m if m.any() else np.ones(len(px), bool)
        neutral = m & (C <= np.median(C[m]))   # the less colorful half of this tonal range
        v += [px[neutral, 1].mean(), px[neutral, 2].mean()]
    return np.array(v)


def neutral_cast(s1: Signature, s2: Signature) -> float:
    """R7: the color cast of each tonal range, measured on its less colorful pixels.

    Strongly colored objects (a red wall, a yellow raft) are mostly content; a grade shows
    up as a tint on greys, whites and skin. This representation keeps only that tint.
    Limitation: if one strongly colored object fills most of a tonal range (e.g. a flat,
    evenly lit wall covering the midtones), it becomes that range's "less colorful half"
    and is mistaken for a cast.
    """
    return float(np.linalg.norm(_cast_vector(s1.pixels) - _cast_vector(s2.pixels)))


OPPONENT_METRICS = {
    "tonal": tonal_ranges,
    "cast": neutral_cast,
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
    assert s1.space == "oklab" and s1.chroma_weight == 1 == s2.chroma_weight
    a, b = s1.pixels, s2.pixels
    Ca, Cb = np.hypot(a[:, 1], a[:, 2]), np.hypot(b[:, 1], b[:, 2])
    hue_deg = _circular_w1(_hue_hist(a), _hue_hist(b)) * 10.0
    return {
        "tone": _w1_1d(a[:, 0], b[:, 0]),
        "chroma": _w1_1d(Ca, Cb),
        "hue": hue_deg / 180.0 * min(Ca.mean(), Cb.mean()),
    }
