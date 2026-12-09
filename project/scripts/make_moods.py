"""Color grade every Kodak image into several moods (the stimuli for the rating study).

Usage (from project/):  python scripts/make_moods.py [--random N] [--seed S]

Outputs:
  data/moods/<mood>/kodimXX.png   graded images
  data/moods/grades.json          exact slider values of every mood
  data/moods/contact_sheet.jpg    originals vs moods for a few images
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from colorsim import srgb_to_oklab, oklab_to_srgb  # noqa: E402
from colorsim.grade import MOODS, apply_develop, random_develop  # noqa: E402

DATA = Path(__file__).resolve().parent.parent / "data"
SHEET_IMAGES = ["kodim03", "kodim05", "kodim14", "kodim19", "kodim23"]


def load(path):
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.float64) / 255.0


def to_image(rgb):
    return Image.fromarray(np.round(rgb * 255).astype(np.uint8))


def contact_sheet(rows, names, path, thumb_w=256):
    thumb_h, label_h, pad = thumb_w * 2 // 3, 22, 6
    W = pad + len(names) * (thumb_w + pad)
    H = label_h + pad + len(rows) * (thumb_h + pad)
    sheet = Image.new("RGB", (W, H), (42, 42, 42))
    draw = ImageDraw.Draw(sheet)
    for c, name in enumerate(names):
        draw.text((pad + c * (thumb_w + pad) + 4, 5), name, fill=(220, 220, 220))
    for r, row in enumerate(rows):
        for c, im in enumerate(row):
            im = im.copy()
            im.thumbnail((thumb_w, thumb_h), Image.LANCZOS)
            sheet.paste(im, (pad + c * (thumb_w + pad) + (thumb_w - im.width) // 2,
                             label_h + pad + r * (thumb_h + pad)))
    sheet.save(path, quality=90)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--random", type=int, default=2, help="number of random moods to add")
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()

    kodak = sorted((DATA / "kodak").glob("kodim*.png"))
    if not kodak:
        sys.exit("No Kodak images found. Run: python scripts/fetch_kodak.py")

    rng = np.random.default_rng(args.seed)
    moods = dict(MOODS)
    for i in range(args.random):
        moods[f"random_{i + 1}"] = random_develop(rng)

    out = DATA / "moods"
    out.mkdir(parents=True, exist_ok=True)
    (out / "grades.json").write_text(json.dumps({k: v.to_dict() for k, v in moods.items()}, indent=2))

    sheet = {n: [] for n in SHEET_IMAGES}
    for path in kodak:
        rgb = load(path)
        lab = srgb_to_oklab(rgb)
        if path.stem in sheet:
            sheet[path.stem].append(to_image(rgb))
        for name, params in moods.items():
            img = to_image(oklab_to_srgb(apply_develop(lab, params)))
            (out / name).mkdir(exist_ok=True)
            img.save(out / name / f"{path.stem}.png")
            if path.stem in sheet:
                sheet[path.stem].append(img)
        print(f"graded {path.stem}")

    contact_sheet(list(sheet.values()), ["original"] + list(moods), out / "contact_sheet.jpg")
    print(f"Wrote {len(kodak) * len(moods)} images to {out}")


if __name__ == "__main__":
    main()
