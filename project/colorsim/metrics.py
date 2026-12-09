"""Naive global color similarity in OkLab.

Each image is summarised by the mean and standard deviation of its pixels in
OkLab. Two images are compared by the Euclidean distance between those
statistics. This baseline ignores spatial layout and the shape of the color
distribution, which keeps it easy to explain and gives later methods
something to beat.
"""

from dataclasses import dataclass, asdict

import numpy as np

from .oklab import srgb_to_oklab, oklab_to_oklch

# Scale of the distance-to-score mapping: score = 100 * exp(-D / TAU).
# D = 0.02 (about one just-noticeable difference) -> ~87, D = 0.1 -> ~51.
# This is a hand-picked constant, to be calibrated against human judgments later.
DEFAULT_TAU = 0.15


@dataclass
class ColorStats:
    mean: list          # OkLab [L, a, b]
    std: list           # OkLab [sL, sa, sb]
    mean_chroma: float  # mean of per-pixel chroma C
    mean_hue: float     # hue angle (deg) of the mean a,b vector
    mean_lch: list      # mean color expressed as OkLCh

    def to_dict(self):
        return asdict(self)


def image_stats(lab: np.ndarray) -> ColorStats:
    px = lab.reshape(-1, 3)
    mean = px.mean(axis=0)
    std = px.std(axis=0)
    chroma = np.hypot(px[:, 1], px[:, 2])
    lch = oklab_to_oklch(mean)
    return ColorStats(
        mean=mean.tolist(),
        std=std.tolist(),
        mean_chroma=float(chroma.mean()),
        mean_hue=float(lch[2]),
        mean_lch=lch.tolist(),
    )


def _wrap_deg(d):
    return (d + 180.0) % 360.0 - 180.0


def compare(a: ColorStats, b: ColorStats, tau: float = DEFAULT_TAU) -> dict:
    """Compare two images' statistics. Signed deltas are b - a ("how far a must move to reach b")."""
    ma, mb = np.array(a.mean), np.array(b.mean)
    sa, sb = np.array(a.std), np.array(b.std)

    d_mean = float(np.linalg.norm(mb - ma))
    d_std = float(np.linalg.norm(sb - sa))
    distance = float(np.hypot(d_mean, d_std))
    score = float(100.0 * np.exp(-distance / tau))

    # Hue of a near-neutral mean color is unstable, so it is flagged as unreliable.
    hue_reliable = min(a.mean_lch[1], b.mean_lch[1]) > 0.01

    return {
        "score": score,
        "distance": distance,
        "delta_e_mean": d_mean,
        "delta_std": d_std,
        "dL": float(mb[0] - ma[0]),
        "da": float(mb[1] - ma[1]),
        "db": float(mb[2] - ma[2]),
        "dC": float(b.mean_chroma - a.mean_chroma),
        "dh": float(_wrap_deg(b.mean_hue - a.mean_hue)),
        "hue_reliable": bool(hue_reliable),
        "contrast_ratio_L": float(sb[0] / sa[0]) if sa[0] > 1e-6 else None,
        "tau": tau,
    }


def sample_points(lab: np.ndarray, rgb: np.ndarray, n: int = 1500, seed: int = 0) -> dict:
    """Random pixel sample for plotting each image's distribution on the a-b plane."""
    px_lab = lab.reshape(-1, 3)
    px_rgb = rgb.reshape(-1, 3)
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(px_lab), size=min(n, len(px_lab)), replace=False)
    rgb8 = np.round(px_rgb[idx] * 255).astype(int)
    return {
        "L": np.round(px_lab[idx, 0], 4).tolist(),
        "a": np.round(px_lab[idx, 1], 4).tolist(),
        "b": np.round(px_lab[idx, 2], 4).tolist(),
        "rgb": [f"#{r:02x}{g:02x}{b:02x}" for r, g, b in rgb8],
    }


def analyze(rgb: np.ndarray) -> tuple[np.ndarray, ColorStats]:
    lab = srgb_to_oklab(rgb)
    return lab, image_stats(lab)
