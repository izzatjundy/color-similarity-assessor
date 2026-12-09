# Evaluation summary

Raters: anella, izzat. Agreement = share of non-tie answers a metric matches; brackets are 95% Wilson intervals.

## Humans

- anella: 220 answers, 0 ties, self-consistency on repeats 90.0% [70%–97%], n=20
- izzat: 220 answers, 1 ties, self-consistency on repeats 95.0% [76%–99%], n=20
- Agreement between anella and izzat: **75.9% [69%–81%]**, n=199

## A. Plain metrics (each space as defined, k = 1)

| Metric | anella | izzat | pooled | consensus |
|---|---|---|---|---|
| Sliced Wasserstein · CIELAB | 71.5% [65%–77%] | 71.4% [65%–77%] | 71.4% [67%–76%] | 78.1% [71%–84%] |
| Palette EMD · CIELAB | 71.0% [64%–77%] | 70.9% [64%–77%] | 70.9% [66%–75%] | 77.5% [70%–83%] |
| Tone+chroma+hue (fitted) · OkLab | 75.0% [69%–80%] | 72.4% [66%–78%] | 71.4% [67%–76%] | 77.5% [70%–83%] |
| Mean/std · CIELAB | 70.5% [64%–76%] | 68.3% [62%–74%] | 69.4% [65%–74%] | 75.5% [68%–82%] |
| Chroma only · OkLab | 71.5% [65%–77%] | 66.3% [60%–73%] | 68.9% [64%–73%] | 74.8% [67%–81%] |
| Palette EMD (CIEDE2000) · CIELAB | 67.0% [60%–73%] | 69.8% [63%–76%] | 68.4% [64%–73%] | 74.2% [67%–80%] |
| Histogram int. · RGB | 66.0% [59%–72%] | 69.3% [63%–75%] | 67.7% [63%–72%] | 73.5% [66%–80%] |
| Histogram int. · OkLab | 66.5% [60%–73%] | 68.3% [62%–74%] | 67.4% [63%–72%] | 72.8% [65%–79%] |
| Histogram int. · CIELAB | 65.5% [59%–72%] | 65.8% [59%–72%] | 65.7% [61%–70%] | 70.9% [63%–78%] |
| Mean/std · RGB | 63.0% [56%–69%] | 61.8% [55%–68%] | 62.4% [58%–67%] | 66.2% [58%–73%] |
| Mean/std · OkLab | 62.0% [55%–68%] | 62.8% [56%–69%] | 62.4% [58%–67%] | 66.2% [58%–73%] |
| Palette EMD · RGB | 63.0% [56%–69%] | 59.8% [53%–66%] | 61.4% [57%–66%] | 64.9% [57%–72%] |
| Sliced Wasserstein · OkLab | 62.5% [56%–69%] | 60.3% [53%–67%] | 61.4% [57%–66%] | 64.9% [57%–72%] |
| Palette EMD · OkLab | 59.5% [53%–66%] | 60.3% [53%–67%] | 59.9% [55%–65%] | 62.9% [55%–70%] |
| Sliced Wasserstein · RGB | 58.5% [52%–65%] | 58.3% [51%–65%] | 58.4% [54%–63%] | 60.9% [53%–68%] |
| Tone only · OkLab | 58.0% [51%–65%] | 57.8% [51%–64%] | 57.9% [53%–63%] | 60.3% [52%–68%] |
| Hue only · OkLab | 54.0% [47%–61%] | 61.3% [54%–68%] | 57.6% [53%–62%] | 60.3% [52%–68%] |

Consensus = the 151 questions where all raters gave the same answer.

## B. Held-out chroma weight (k chosen on one rater, scored on the other)

| Metric | Tuned on → tested on | k | Plain (k=1) | Weighted | Gain |
|---|---|---|---|---|---|
| Mean/std · CIELAB | anella → izzat | 2 | 68.3% [62%–74%] | 73.4% [67%–79%] | +5.0% |
| Mean/std · CIELAB | izzat → anella | 3 | 70.5% [64%–76%] | 72.5% [66%–78%] | +2.0% |
| Sliced Wasserstein · CIELAB | anella → izzat | 1.5 | 71.4% [65%–77%] | 72.9% [66%–79%] | +1.5% |
| Sliced Wasserstein · CIELAB | izzat → anella | 6 | 71.5% [65%–77%] | 73.5% [67%–79%] | +2.0% |
| Palette EMD · CIELAB | anella → izzat | 1.5 | 70.9% [64%–77%] | 70.4% [64%–76%] | -0.5% |
| Palette EMD · CIELAB | izzat → anella | 6 | 71.0% [64%–77%] | 71.0% [64%–77%] | +0.0% |
| Mean/std · OkLab | anella → izzat | 4 | 62.8% [56%–69%] | 71.9% [65%–78%] | +9.0% |
| Mean/std · OkLab | izzat → anella | 12 | 62.0% [55%–68%] | 70.5% [64%–76%] | +8.5% |
| Sliced Wasserstein · OkLab | anella → izzat | 6 | 60.3% [53%–67%] | 73.9% [67%–79%] | +13.6% |
| Sliced Wasserstein · OkLab | izzat → anella | 8 | 62.5% [56%–69%] | 71.5% [65%–77%] | +9.0% |
| Palette EMD · OkLab | anella → izzat | 6 | 60.3% [53%–67%] | 72.9% [66%–79%] | +12.6% |
| Palette EMD · OkLab | izzat → anella | 12 | 59.5% [53%–66%] | 69.0% [62%–75%] | +9.5% |
| Palette EMD (CIEDE2000) · CIELAB | anella → izzat | 2 | 69.8% [63%–76%] | 74.4% [68%–80%] | +4.5% |
| Palette EMD (CIEDE2000) · CIELAB | izzat → anella | 3 | 67.0% [60%–73%] | 69.0% [62%–75%] | +2.0% |
| Tone+chroma+hue (fitted) · OkLab | anella → izzat | – | – | 65.3% [58%–72%] | – |
| Tone+chroma+hue (fitted) · OkLab | izzat → anella | – | – | 72.0% [65%–78%] | – |

## C. Agreement vs chroma weight k (pooled, in-sample sensitivity)

| Metric | k=1 | k=1.5 | k=2 | k=3 | k=4 | k=6 | k=8 | k=12 |
|---|---|---|---|---|---|---|---|---|
| Mean/std · CIELAB | 69.4% | 72.4% | 73.4% | 73.4% | 72.9% | 72.9% | 72.4% | 71.9% |
| Sliced Wasserstein · CIELAB | 71.4% | 73.4% | 72.9% | 73.9% | 74.4% | 75.2% | 74.2% | 74.2% |
| Palette EMD · CIELAB | 70.9% | 71.4% | 72.4% | 71.7% | 73.2% | 73.7% | 72.7% | 71.7% |
| Mean/std · OkLab | 62.4% | 62.9% | 64.4% | 68.9% | 71.9% | 71.9% | 71.9% | 72.4% |
| Sliced Wasserstein · OkLab | 61.4% | 62.9% | 66.4% | 69.9% | 71.9% | 73.4% | 73.4% | 73.9% |
| Palette EMD · OkLab | 59.9% | 63.4% | 64.9% | 67.9% | 71.4% | 72.4% | 71.9% | 71.4% |
| Palette EMD (CIEDE2000) · CIELAB | 68.4% | 71.9% | 73.4% | 72.4% | 71.4% | 71.9% | 72.2% | 72.7% |

## D. Breakdown (pooled answers; weighted k chosen on pooled answers, in-sample)

| Metric | cross_mood | same_image | random | easy (fast) | hard (slow) |
|---|---|---|---|---|---|
| Sliced Wasserstein · OkLab | 53.8% | 71.7% | 61.3% | 65.5% | 57.3% |
| Sliced Wasserstein · OkLab (k=12) | 70.0% | 81.7% | 71.4% | 85.5% | 62.3% |
| Sliced Wasserstein · CIELAB | 65.0% | 78.3% | 73.1% | 80.5% | 62.3% |
| Sliced Wasserstein · CIELAB (k=6) | 70.0% | 81.7% | 75.6% | 85.5% | 64.8% |
| Palette EMD (CIEDE2000) · CIELAB | 61.3% | 75.0% | 71.4% | 76.5% | 60.3% |
| *Rater vs rater* | 70.0% | 83.3% | 76.3% | 85.0% | 66.7% |
| n (answers) | 160 | 120 | 119 | 200 | 199 |

## E. Paired comparisons on consensus (exact McNemar)

- Sliced Wasserstein · OkLab (k=12) vs Sliced Wasserstein · OkLab: only first right 33, only second right 8, p = 0.000
- Sliced Wasserstein · OkLab (k=12) vs Sliced Wasserstein · CIELAB (k=6): only first right 2, only second right 5, p = 0.453
- Sliced Wasserstein · OkLab (k=12) vs Sliced Wasserstein · CIELAB: only first right 9, only second right 4, p = 0.267
- Sliced Wasserstein · OkLab (k=12) vs Palette EMD (CIEDE2000) · CIELAB: only first right 17, only second right 6, p = 0.035
