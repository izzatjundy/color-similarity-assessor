"""Move a source image's colors toward a target image's, in OkLab.

Methods (all blended by `strength` in [0, 1]):
  - "mean":    shift every pixel by (mu_target - mu_source). Matches the average
               color only; contrast and saturation spread are unchanged.
  - "meanstd": Reinhard-style transfer, (x - mu_s) * (sigma_t / sigma_s) + mu_t,
               per OkLab channel. Matches both the average and the spread.
"""

import numpy as np

from .oklab import oklab_to_srgb

METHODS = ("mean", "meanstd")


def transfer(src_lab: np.ndarray, tgt_lab: np.ndarray, method: str = "meanstd",
             strength: float = 1.0, channels=(True, True, True)) -> np.ndarray:
    """Return the transferred image in OkLab. `channels` toggles L, a, b individually."""
    if method not in METHODS:
        raise ValueError(f"unknown method {method!r}, expected one of {METHODS}")

    src = src_lab.reshape(-1, 3)
    tgt = tgt_lab.reshape(-1, 3)
    mu_s, mu_t = src.mean(axis=0), tgt.mean(axis=0)

    if method == "mean":
        out = src + (mu_t - mu_s)
    else:
        sd_s, sd_t = src.std(axis=0), tgt.std(axis=0)
        gain = np.where(sd_s > 1e-6, sd_t / np.maximum(sd_s, 1e-6), 1.0)
        out = (src - mu_s) * gain + mu_t

    mask = np.array(channels, dtype=bool)
    out = np.where(mask, out, src)
    strength = float(np.clip(strength, 0.0, 1.0))
    out = src + strength * (out - src)
    out[:, 0] = np.clip(out[:, 0], 0.0, 1.0)
    return out.reshape(src_lab.shape)


def to_srgb(lab: np.ndarray) -> np.ndarray:
    return oklab_to_srgb(lab, clip=True)
