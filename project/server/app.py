"""FastAPI backend for the color similarity assessor GUI.

Run from project/:  python -m uvicorn server.app:app --reload
Then open http://127.0.0.1:8000
"""

import base64
import io
import json
import os
import re
import uuid
from collections import OrderedDict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageOps
from pydantic import BaseModel, Field

from colorsim import analyze, compare, sample_points, transfer, METHODS, DEFAULT_TAU
from colorsim.transfer import to_srgb
from colorsim.oklab import srgb_to_oklab

PREVIEW_MAX = 1024   # working resolution for analysis and live preview
FULL_MAX = 6000      # cap for exported full-resolution results
STORE_LIMIT = 16

WEB_DIR = Path(__file__).resolve().parent.parent / "web"

app = FastAPI(title="Color Similarity Assessor")
_store: "OrderedDict[str, dict]" = OrderedDict()


def _to_array(img: Image.Image) -> np.ndarray:
    return np.asarray(img, dtype=np.float64) / 255.0


def _fit(img: Image.Image, max_side: int) -> Image.Image:
    if max(img.size) <= max_side:
        return img
    img = img.copy()
    img.thumbnail((max_side, max_side), Image.LANCZOS)
    return img


def _get(image_id: str) -> dict:
    item = _store.get(image_id)
    if item is None:
        raise HTTPException(404, f"image {image_id} not found (re-upload it)")
    _store.move_to_end(image_id)
    return item


def _encode(rgb: np.ndarray, fmt: str = "JPEG") -> bytes:
    img = Image.fromarray(np.round(rgb * 255).astype(np.uint8))
    buf = io.BytesIO()
    img.save(buf, format=fmt, **({"quality": 92} if fmt == "JPEG" else {}))
    return buf.getvalue()


@app.post("/api/images")
async def upload_image(file: UploadFile = File(...)):
    try:
        img = Image.open(io.BytesIO(await file.read()))
        img = ImageOps.exif_transpose(img).convert("RGB")
    except Exception as exc:
        raise HTTPException(400, f"could not read image: {exc}")

    full = _fit(img, FULL_MAX)
    preview = _to_array(_fit(img, PREVIEW_MAX))
    lab, stats = analyze(preview)

    image_id = uuid.uuid4().hex[:12]
    _store[image_id] = {"name": file.filename, "full": full, "rgb": preview, "lab": lab, "stats": stats}
    while len(_store) > STORE_LIMIT:
        _store.popitem(last=False)

    return {
        "id": image_id,
        "name": file.filename,
        "width": img.width,
        "height": img.height,
        "stats": stats.to_dict(),
        "samples": sample_points(lab, preview),
    }


class CompareReq(BaseModel):
    a: str
    b: str
    tau: float = Field(DEFAULT_TAU, gt=0)


@app.post("/api/compare")
def compare_images(req: CompareReq):
    return compare(_get(req.a)["stats"], _get(req.b)["stats"], tau=req.tau)


class TransferReq(BaseModel):
    source: str
    target: str
    method: str = "meanstd"
    strength: float = Field(1.0, ge=0, le=1)
    channels: list[bool] = [True, True, True]
    tau: float = Field(DEFAULT_TAU, gt=0)


def _check(req: TransferReq):
    if req.method not in METHODS:
        raise HTTPException(400, f"method must be one of {METHODS}")
    if len(req.channels) != 3:
        raise HTTPException(400, "channels must have 3 booleans (L, a, b)")


@app.post("/api/transfer")
def transfer_preview(req: TransferReq):
    _check(req)
    src, tgt = _get(req.source), _get(req.target)
    out_lab = transfer(src["lab"], tgt["lab"], req.method, req.strength, req.channels)
    out_rgb = to_srgb(out_lab)
    # Re-analyse the clipped sRGB result so the score reflects what is actually displayed.
    res_lab, res_stats = analyze(out_rgb)
    return {
        "image": "data:image/jpeg;base64," + base64.b64encode(_encode(out_rgb)).decode(),
        "stats": res_stats.to_dict(),
        "samples": sample_points(res_lab, out_rgb),
        "before": compare(src["stats"], tgt["stats"], tau=req.tau),
        "after": compare(res_stats, tgt["stats"], tau=req.tau),
    }


@app.post("/api/export")
def transfer_export(req: TransferReq):
    _check(req)
    src, tgt = _get(req.source), _get(req.target)
    full_lab = srgb_to_oklab(_to_array(src["full"]))
    # Transfer statistics come from the full source and the target preview.
    out_lab = transfer(full_lab, tgt["lab"], req.method, req.strength, req.channels)
    png = _encode(to_srgb(out_lab), fmt="PNG")
    return Response(png, media_type="image/png",
                    headers={"Content-Disposition": 'attachment; filename="matched.png"'})


# ---------- Rating study ----------

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
RATINGS_DIR = PROJECT_DIR / "ratings"
_NAME_RE = re.compile(r"^[A-Za-z0-9_-]{1,40}$")


def _image_path(version: str, name: str) -> Path:
    if not (_NAME_RE.match(version) and _NAME_RE.match(name)):
        raise HTTPException(400, "bad image name")
    if version == "original":
        return DATA_DIR / "kodak" / f"{name}.png"
    return DATA_DIR / "moods" / version / f"{name}.png"


@app.get("/img/{version}/{name}")
def study_image(version: str, name: str):
    path = _image_path(version, name)
    if not path.is_file():
        raise HTTPException(404, "image not found (run scripts/fetch_kodak.py and scripts/make_moods.py)")
    return FileResponse(path, headers={"Cache-Control": "max-age=86400"})


@app.get("/api/triplets")
def get_triplets():
    path = RATINGS_DIR / "triplets.json"
    if not path.is_file():
        raise HTTPException(404, "ratings/triplets.json missing (run scripts/make_triplets.py)")
    return json.loads(path.read_text())


def _rater_file(rater: str) -> Path:
    if not _NAME_RE.match(rater):
        raise HTTPException(400, "rater name: letters, digits, _ or - only")
    return RATINGS_DIR / f"{rater.lower()}.jsonl"


@app.get("/api/ratings/{rater}")
def get_ratings(rater: str):
    path = _rater_file(rater)
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


class Rating(BaseModel):
    rater: str
    triplet: str
    choice: str              # "b", "c" or "tie"
    left: str                # which of b/c was shown on the left
    ms: int = Field(ge=0)    # response time


@app.post("/api/ratings")
def add_rating(r: Rating):
    if r.choice not in ("b", "c", "tie") or r.left not in ("b", "c"):
        raise HTTPException(400, "choice must be b/c/tie and left must be b/c")
    path = _rater_file(r.rater)
    rec = r.model_dump() | {"time": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")
    return {"ok": True}


ROLES = ("colorist", "photographer", "designer", "other_creative", "none")
DEVICES = ("laptop", "desktop", "tablet", "phone")


class Profile(BaseModel):
    rater: str
    role: str
    years: int = Field(ge=0, le=80)
    device: str
    filter_off: bool         # night mode / blue-light filter turned off
    screen: str = Field(max_length=40)
    user_agent: str = Field(max_length=300)


def _profile_file(rater: str) -> Path:
    return _rater_file(rater).with_suffix(".profile.json")


@app.get("/api/profile/{rater}")
def get_profile(rater: str):
    path = _profile_file(rater)
    return json.loads(path.read_text()) if path.is_file() else None


@app.post("/api/profile")
def save_profile(p: Profile):
    if p.role not in ROLES or p.device not in DEVICES:
        raise HTTPException(400, f"role must be one of {ROLES}, device one of {DEVICES}")
    rec = p.model_dump() | {"rater": p.rater.lower(),
                            "time": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    _profile_file(p.rater).write_text(json.dumps(rec, indent=1))
    return {"ok": True}


# Study-only mode (STUDY_ONLY=1): when the server is reachable by other people, expose the
# rating study and nothing else (no image upload / assessor endpoints).
_STUDY_ONLY = os.environ.get("STUDY_ONLY") == "1"
_STUDY_PATHS = ("/rate.html", "/rate.js", "/rate.css", "/img/", "/api/triplets", "/api/ratings", "/api/profile")


@app.middleware("http")
async def study_only_guard(request: Request, call_next):
    if _STUDY_ONLY:
        path = request.url.path
        if path == "/":
            return RedirectResponse("/rate.html")
        if not path.startswith(_STUDY_PATHS):
            return Response("Not found", status_code=404)
    return await call_next(request)


app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="web")
