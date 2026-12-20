"""Download the 24-image Kodak Lossless True Color Image Suite into data/kodak/.

Usage (from project/):  python scripts/fetch_kodak.py
"""

import sys
import urllib.request
from pathlib import Path

BASE = "https://r0k.us/graphics/kodak/kodak/kodim{:02d}.png"
OUT = Path(__file__).resolve().parent.parent / "data" / "kodak"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for i in range(1, 25):
        dst = OUT / f"kodim{i:02d}.png"
        if dst.exists() and dst.stat().st_size > 0:
            continue
        url = BASE.format(i)
        print(f"downloading {url}")
        req = urllib.request.Request(url, headers={"User-Agent": "python-urllib"})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
        if not data.startswith(b"\x89PNG"):
            sys.exit(f"{url} did not return a PNG")
        dst.write_bytes(data)
    print(f"{len(list(OUT.glob('*.png')))} images in {OUT}")


if __name__ == "__main__":
    main()
