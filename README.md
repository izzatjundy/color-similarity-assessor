# color-similarity-assessor

Color similarity assessor with OkLab, plus reference-based color matching ("move the source toward the target's colors").

## Layout

- `project/colorsim/`: core library (OkLab conversion, naive similarity metric, color transfer). The GUI and the experiment scripts both import it.
- `project/server/`: FastAPI backend.
- `project/web/`: frontend (plain HTML/JS, served by FastAPI).
- `project/scripts/`: dataset download, mood grading, question generation, evaluation.
- `project/ratings/`: the fixed question list and every rater's answers (tracked in git, do not delete).
- `project/results/`: evaluation output.
- `project/tests/`: sanity tests for the color math.
- `report/`: paper (IEEE conference LaTeX template).

## Run the GUI

```bash
cd project
pip install -r requirements.txt
python -m uvicorn server.app:app --reload
```

Open http://127.0.0.1:8000, load a **source** image (the one to adjust) and a **target** image (the reference look).

## Rating study

```bash
cd project
python scripts/fetch_kodak.py        # 24 Kodak images -> data/kodak
python scripts/make_moods.py         # 8 graded versions -> data/moods
python scripts/make_triplets.py      # only once: fixed question list -> ratings/triplets.json
python -m uvicorn server.app:app     # then open http://127.0.0.1:8000/rate.html
python scripts/evaluate.py           # metric vs human agreement -> results/
```

## Tests

```bash
cd project
python -m pytest -q tests
```

## Current method (naive baseline)

- Each image is summarised by its per-channel mean μ and standard deviation σ in OkLab.
- Distance: D = √(‖μ₁−μ₂‖² + ‖σ₁−σ₂‖²). Score = 100·exp(−D/τ), with τ = 0.15 by default (hand-picked, to be calibrated).
- Transfer: *mean shift* (x + μ_t − μ_s) or *mean + std* (Reinhard-style, (x−μ_s)·σ_t/σ_s + μ_t), applied per OkLab channel and blended by a strength value.
- Images are assumed to be sRGB (embedded ICC profiles are ignored).
