"""Lightroom-style develop controls, implemented in OkLab.

Every control is expressed in the units a user sees on a slider (mostly -100..100),
so the same parameter set drives the GUI, the mood presets and the automatic matcher.

Processing order (similar to a typical raw developer):
  white balance -> exposure -> contrast -> highlights / shadows -> fade
  -> vibrance -> saturation -> color grading (shadows / midtones / highlights)

Why OkLab: L is perceived lightness and (a, b) is color, so tone controls do not shift
hue and color controls do not shift lightness.
"""

from dataclasses import dataclass, asdict, fields

import numpy as np


@dataclass
class Develop:
    temp: float = 0.0        # -100 (cool / blue) .. 100 (warm / yellow)
    tint: float = 0.0        # -100 (green) .. 100 (magenta)
    exposure: float = 0.0    # EV stops, -3 .. 3
    contrast: float = 0.0    # -100 .. 100
    highlights: float = 0.0  # -100 .. 100
    shadows: float = 0.0     # -100 .. 100
    fade: float = 0.0        # 0 .. 100, lifts the black point and mutes color
    vibrance: float = 0.0    # -100 .. 100, saturation that spares already-saturated colors
    saturation: float = 0.0  # -100 (grey) .. 100
    sh_hue: float = 0.0      # color grading: hue (deg, OkLab) and amount (0..100) per tonal range
    sh_sat: float = 0.0
    mid_hue: float = 0.0
    mid_sat: float = 0.0
    hi_hue: float = 0.0
    hi_sat: float = 0.0

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, d):
        names = {f.name for f in fields(cls)}
        return cls(**{k: float(v) for k, v in d.items() if k in names})


# Slider ranges, shared with the GUI and the matcher.
RANGES = {
    "temp": (-100, 100), "tint": (-100, 100), "exposure": (-3, 3),
    "contrast": (-100, 100), "highlights": (-100, 100), "shadows": (-100, 100),
    "fade": (0, 100), "vibrance": (-100, 100), "saturation": (-100, 100),
    "sh_hue": (0, 360), "sh_sat": (0, 100), "mid_hue": (0, 360), "mid_sat": (0, 100),
    "hi_hue": (0, 360), "hi_sat": (0, 100),
}

# Strength constants: how much one full slider moves things in OkLab.
WB_MAX = 0.06          # a/b shift at full temp/tint, scaled by lightness
TONE_MAX = 0.12        # peak L change of highlights/shadows at +-100
FADE_BLACK = 0.2       # black point at fade 100
GRADE_MAX = 0.08       # chroma of the color-grading tint at amount 100


def _hue_vec(hue_deg, amount):
    t = np.radians(hue_deg)
    return GRADE_MAX * amount / 100.0 * np.array([np.cos(t), np.sin(t)])


def tonal_weights(L):
    """Soft masks for shadows, midtones and highlights (each peaks at 1)."""
    return (1.0 - L) ** 2, 4.0 * L * (1.0 - L), L ** 2


def apply_develop(lab: np.ndarray, p: Develop) -> np.ndarray:
    lab = np.array(lab, dtype=np.float64, copy=True)
    L, ab = lab[..., 0], lab[..., 1:]

    # White balance: shift a/b in proportion to lightness, so pure black stays neutral.
    ab = ab + (WB_MAX / 100.0) * np.array([p.tint, p.temp]) * np.clip(L, 0, 1)[..., None]

    # Exposure: scaling linear light by k scales the whole OkLab vector by k^(1/3).
    if p.exposure:
        k = 2.0 ** (p.exposure / 3.0)
        L, ab = L * k, ab * k
    L = np.clip(L, 0.0, 1.0)

    # Contrast: an S-curve (or its inverse) that keeps black and white fixed.
    if p.contrast:
        g = 2.0 ** (p.contrast / 100.0)
        Lg = L ** g
        L = Lg / (Lg + (1.0 - L) ** g + 1e-12)

    # Highlights / shadows: smooth bumps that leave 0 and 1 in place and stay monotonic.
    if p.shadows:
        L = L + p.shadows / 100.0 * TONE_MAX * 6.75 * L * (1.0 - L) ** 2
    if p.highlights:
        L = L + p.highlights / 100.0 * TONE_MAX * 6.75 * L ** 2 * (1.0 - L)

    # Fade: raise the black point and mute color a little.
    if p.fade:
        f = p.fade / 100.0
        L = FADE_BLACK * f + (1.0 - FADE_BLACK * f) * L
        ab = ab * (1.0 - 0.3 * f)

    # Vibrance boosts low-chroma pixels more than already-saturated ones.
    if p.vibrance:
        C = np.hypot(ab[..., 0], ab[..., 1])
        ab = ab * (1.0 + p.vibrance / 100.0 * np.clip(1.0 - C / 0.2, 0.0, 1.0))[..., None]
    if p.saturation:
        ab = ab * max(0.0, 1.0 + p.saturation / 100.0)

    # Color grading wheels.
    w_sh, w_mid, w_hi = tonal_weights(np.clip(L, 0, 1))
    ab = (ab + w_sh[..., None] * _hue_vec(p.sh_hue, p.sh_sat)
             + w_mid[..., None] * _hue_vec(p.mid_hue, p.mid_sat)
             + w_hi[..., None] * _hue_vec(p.hi_hue, p.hi_sat))

    out = np.empty_like(lab)
    out[..., 0] = np.clip(L, 0.0, 1.0)
    out[..., 1:] = ab
    return out


# OkLab hue angles: ~30 deg pink/red, ~70 orange, ~110 yellow, ~145 green,
# ~195 teal/cyan, ~250 blue, ~310 purple.
MOODS = {
    "teal_orange": Develop(contrast=25, saturation=10, sh_hue=200, sh_sat=70, hi_hue=65, hi_sat=60),
    "golden_hour": Develop(temp=45, tint=15, exposure=0.15, shadows=20, saturation=15, hi_hue=75, hi_sat=40),
    "moonlight": Develop(temp=-60, tint=-10, exposure=-0.6, highlights=-30, saturation=-45, sh_hue=245, sh_sat=40),
    "faded_film": Develop(contrast=-25, fade=60, saturation=-10, sh_hue=170, sh_sat=35, hi_hue=85, hi_sat=25),
    "bleach_bypass": Develop(contrast=55, highlights=-15, saturation=-55),
    "neon_night": Develop(exposure=-0.3, contrast=35, vibrance=40, sh_hue=300, sh_sat=75, hi_hue=195, hi_sat=50),
}


def random_develop(rng: np.random.Generator) -> Develop:
    """Sample a plausible random mood, with every value inside the slider ranges."""
    return Develop(
        temp=float(rng.uniform(-50, 50)), tint=float(rng.uniform(-25, 25)),
        exposure=float(rng.uniform(-0.7, 0.5)), contrast=float(rng.uniform(-35, 45)),
        highlights=float(rng.uniform(-40, 30)), shadows=float(rng.uniform(-30, 40)),
        fade=float(rng.choice([0.0, rng.uniform(15, 60)])),
        vibrance=float(rng.uniform(-30, 40)), saturation=float(rng.uniform(-50, 30)),
        sh_hue=float(rng.uniform(0, 360)), sh_sat=float(rng.uniform(0, 70)),
        mid_hue=float(rng.uniform(0, 360)), mid_sat=float(rng.choice([0.0, rng.uniform(0, 40)])),
        hi_hue=float(rng.uniform(0, 360)), hi_sat=float(rng.uniform(0, 60)),
    )
