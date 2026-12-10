# Evaluation summary

Raters: anella, izzat. Agreement = share of non-tie answers a metric matches; brackets are 95% Wilson intervals.

## Humans

- anella (photographer, 2 y): 220 answers, 0 ties, self-consistency on repeats 90.0% [70%–97%], n=20
- izzat (colorist, 10 y): 220 answers, 0 ties, self-consistency on repeats 95.0% [76%–99%], n=20
- **Human reference** (each rater vs the majority of the others, pooled): **76.0% [72%–80%]**, n=400
  - anella vs izzat: 76.0% [70%–81%]

## A. Plain metrics (each space as defined, k = 1)

| Metric | anella | izzat | pooled | consensus |
|---|---|---|---|---|
| Tonal ranges · CIELAB | 73.5% [67%–79%] | 70.5% [64%–76%] | 72.0% [67%–76%] | 78.9% [72%–85%] |
| Sliced Wasserstein · CIELAB | 71.5% [65%–77%] | 71.5% [65%–77%] | 71.5% [67%–76%] | 78.3% [71%–84%] |
| Palette EMD · CIELAB | 71.0% [64%–77%] | 71.0% [64%–77%] | 71.0% [66%–75%] | 77.6% [70%–84%] |
| Mean/std · CIELAB | 70.5% [64%–76%] | 68.5% [62%–75%] | 69.5% [65%–74%] | 75.7% [68%–82%] |
| Chroma only · OkLab | 71.5% [65%–77%] | 66.5% [60%–73%] | 69.0% [64%–73%] | 75.0% [68%–81%] |
| Neutral cast · CIELAB | 68.0% [61%–74%] | 69.0% [62%–75%] | 68.5% [64%–73%] | 74.3% [67%–81%] |
| Palette EMD (CIEDE2000) · CIELAB | 67.0% [60%–73%] | 70.0% [63%–76%] | 68.5% [64%–73%] | 74.3% [67%–81%] |
| Tone+chroma+hue (fitted) · OkLab | 75.0% [69%–80%] | 75.0% [69%–80%] | 70.8% [66%–75%] | 74.3% [67%–81%] |
| Histogram int. · RGB | 66.0% [59%–72%] | 69.0% [62%–75%] | 67.5% [63%–72%] | 73.0% [65%–79%] |
| Histogram int. · OkLab | 66.5% [60%–73%] | 68.5% [62%–75%] | 67.5% [63%–72%] | 73.0% [65%–79%] |
| Neutral cast · OkLab | 68.0% [61%–74%] | 67.0% [60%–73%] | 67.5% [63%–72%] | 73.0% [65%–79%] |
| Color moments · CIELAB | 67.0% [60%–73%] | 66.0% [59%–72%] | 66.5% [62%–71%] | 71.7% [64%–78%] |
| Histogram int. · CIELAB | 65.5% [59%–72%] | 65.5% [59%–72%] | 65.5% [61%–70%] | 70.4% [63%–77%] |
| Mean/std · RGB | 63.0% [56%–69%] | 62.0% [55%–68%] | 62.5% [58%–67%] | 66.4% [59%–73%] |
| Mean/std · OkLab | 62.0% [55%–68%] | 63.0% [56%–69%] | 62.5% [58%–67%] | 66.4% [59%–73%] |
| Color moments · OkLab | 62.0% [55%–68%] | 63.0% [56%–69%] | 62.5% [58%–67%] | 66.4% [59%–73%] |
| Palette EMD · RGB | 63.0% [56%–69%] | 60.0% [53%–67%] | 61.5% [57%–66%] | 65.1% [57%–72%] |
| Sliced Wasserstein · OkLab | 62.5% [56%–69%] | 60.5% [54%–67%] | 61.5% [57%–66%] | 65.1% [57%–72%] |
| Palette EMD · OkLab | 59.5% [53%–66%] | 60.5% [54%–67%] | 60.0% [55%–65%] | 63.2% [55%–70%] |
| Tonal ranges · OkLab | 59.5% [53%–66%] | 59.5% [53%–66%] | 59.5% [55%–64%] | 62.5% [55%–70%] |
| Sliced Wasserstein · RGB | 58.5% [52%–65%] | 58.5% [52%–65%] | 58.5% [54%–63%] | 61.2% [53%–69%] |
| Tone only · OkLab | 58.0% [51%–65%] | 58.0% [51%–65%] | 58.0% [53%–63%] | 60.5% [53%–68%] |
| Hue only · OkLab | 54.0% [47%–61%] | 61.0% [54%–67%] | 57.5% [53%–62%] | 59.9% [52%–67%] |
| Color moments · RGB | 58.0% [51%–65%] | 56.0% [49%–63%] | 57.0% [52%–62%] | 59.2% [51%–67%] |

Consensus = the 152 questions where at least 75% of raters agree.

## B. Held-out chroma weight (leave one rater out: k chosen on all other raters)

| Metric | Tuned on → tested on | k | Plain (k=1) | Weighted | Gain |
|---|---|---|---|---|---|
| Mean/std · CIELAB | others → anella | 3 | 70.5% [64%–76%] | 72.5% [66%–78%] | +2.0% |
| Mean/std · CIELAB | others → izzat | 2 | 68.5% [62%–75%] | 73.5% [67%–79%] | +5.0% |
| Color moments · CIELAB | others → anella | 3 | 67.0% [60%–73%] | 66.5% [60%–73%] | -0.5% |
| Color moments · CIELAB | others → izzat | 1.5 | 66.0% [59%–72%] | 70.0% [63%–76%] | +4.0% |
| Tonal ranges · CIELAB | others → anella | 2 | 73.5% [67%–79%] | 72.5% [66%–78%] | -1.0% |
| Tonal ranges · CIELAB | others → izzat | 1 | 70.5% [64%–76%] | 70.5% [64%–76%] | +0.0% |
| Neutral cast · CIELAB | others → anella | 1 | 68.0% [61%–74%] | 68.0% [61%–74%] | +0.0% |
| Neutral cast · CIELAB | others → izzat | 1 | 69.0% [62%–75%] | 69.0% [62%–75%] | +0.0% |
| Sliced Wasserstein · CIELAB | others → anella | 6 | 71.5% [65%–77%] | 73.5% [67%–79%] | +2.0% |
| Sliced Wasserstein · CIELAB | others → izzat | 1.5 | 71.5% [65%–77%] | 73.0% [66%–79%] | +1.5% |
| Palette EMD · CIELAB | others → anella | 6 | 71.0% [64%–77%] | 71.0% [64%–77%] | +0.0% |
| Palette EMD · CIELAB | others → izzat | 1.5 | 71.0% [64%–77%] | 70.5% [64%–76%] | -0.5% |
| Mean/std · OkLab | others → anella | 12 | 62.0% [55%–68%] | 70.5% [64%–76%] | +8.5% |
| Mean/std · OkLab | others → izzat | 4 | 63.0% [56%–69%] | 72.0% [65%–78%] | +9.0% |
| Color moments · OkLab | others → anella | 8 | 62.0% [55%–68%] | 65.5% [59%–72%] | +3.5% |
| Color moments · OkLab | others → izzat | 6 | 63.0% [56%–69%] | 71.5% [65%–77%] | +8.5% |
| Tonal ranges · OkLab | others → anella | 6 | 59.5% [53%–66%] | 72.5% [66%–78%] | +13.0% |
| Tonal ranges · OkLab | others → izzat | 4 | 59.5% [53%–66%] | 70.5% [64%–76%] | +11.0% |
| Neutral cast · OkLab | others → anella | 1 | 68.0% [61%–74%] | 68.0% [61%–74%] | +0.0% |
| Neutral cast · OkLab | others → izzat | 1 | 67.0% [60%–73%] | 67.0% [60%–73%] | +0.0% |
| Sliced Wasserstein · OkLab | others → anella | 8 | 62.5% [56%–69%] | 71.5% [65%–77%] | +9.0% |
| Sliced Wasserstein · OkLab | others → izzat | 6 | 60.5% [54%–67%] | 74.0% [68%–80%] | +13.5% |
| Palette EMD · OkLab | others → anella | 12 | 59.5% [53%–66%] | 69.0% [62%–75%] | +9.5% |
| Palette EMD · OkLab | others → izzat | 6 | 60.5% [54%–67%] | 73.0% [66%–79%] | +12.5% |
| Palette EMD (CIEDE2000) · CIELAB | others → anella | 3 | 67.0% [60%–73%] | 69.0% [62%–75%] | +2.0% |
| Palette EMD (CIEDE2000) · CIELAB | others → izzat | 2 | 70.0% [63%–76%] | 74.5% [68%–80%] | +4.5% |
| Tone+chroma+hue (fitted) · OkLab | others → anella | – | – | 72.0% [65%–78%] | – |
| Tone+chroma+hue (fitted) · OkLab | others → izzat | – | – | 65.5% [59%–72%] | – |

## C. Agreement vs chroma weight k (pooled, in-sample sensitivity)

| Metric | k=1 | k=1.5 | k=2 | k=3 | k=4 | k=6 | k=8 | k=12 |
|---|---|---|---|---|---|---|---|---|
| Mean/std · CIELAB | 69.5% | 72.5% | 73.5% | 73.5% | 73.0% | 73.0% | 72.5% | 72.0% |
| Color moments · CIELAB | 66.5% | 70.0% | 69.0% | 68.5% | 68.5% | 67.5% | 68.0% | 68.0% |
| Tonal ranges · CIELAB | 72.0% | 73.0% | 73.0% | 72.5% | 71.5% | 72.0% | 71.5% | 71.5% |
| Neutral cast · CIELAB | 68.5% | 68.5% | 68.5% | 68.5% | 68.5% | 68.5% | 68.5% | 68.5% |
| Sliced Wasserstein · CIELAB | 71.5% | 73.5% | 73.0% | 74.0% | 74.5% | 75.0% | 74.0% | 74.0% |
| Palette EMD · CIELAB | 71.0% | 71.5% | 72.5% | 71.5% | 73.0% | 73.5% | 72.5% | 71.5% |
| Mean/std · OkLab | 62.5% | 63.0% | 64.5% | 69.0% | 72.0% | 72.0% | 72.0% | 72.5% |
| Color moments · OkLab | 62.5% | 63.5% | 64.0% | 66.0% | 67.5% | 70.0% | 69.0% | 68.0% |
| Tonal ranges · OkLab | 59.5% | 61.5% | 66.0% | 70.5% | 71.5% | 73.0% | 71.5% | 72.0% |
| Neutral cast · OkLab | 67.5% | 67.5% | 67.5% | 67.5% | 67.5% | 67.5% | 67.5% | 67.5% |
| Sliced Wasserstein · OkLab | 61.5% | 63.0% | 66.5% | 70.0% | 72.0% | 73.5% | 73.5% | 74.0% |
| Palette EMD · OkLab | 60.0% | 63.5% | 65.0% | 68.0% | 71.5% | 72.5% | 72.0% | 71.5% |
| Palette EMD (CIEDE2000) · CIELAB | 68.5% | 72.0% | 73.5% | 72.5% | 71.5% | 72.0% | 72.0% | 72.5% |

## D. Breakdown (pooled answers; weighted k chosen on pooled answers, in-sample)

| Metric | cross_mood | same_image | random | easy (fast) | hard (slow) |
|---|---|---|---|---|---|
| Sliced Wasserstein · OkLab | 53.8% | 71.7% | 61.7% | 65.5% | 57.5% |
| Sliced Wasserstein · OkLab (k=12) | 70.0% | 81.7% | 71.7% | 85.5% | 62.5% |
| Sliced Wasserstein · CIELAB | 65.0% | 78.3% | 73.3% | 80.5% | 62.5% |
| Sliced Wasserstein · CIELAB (k=6) | 70.0% | 81.7% | 75.0% | 85.5% | 64.5% |
| Palette EMD (CIEDE2000) · CIELAB | 61.3% | 75.0% | 71.7% | 76.5% | 60.5% |
| *Human reference* | 70.0% | 83.3% | 76.7% | 85.0% | 67.0% |
| n (answers) | 160 | 120 | 120 | 200 | 200 |

## E. Paired comparisons on consensus (exact McNemar)

- Sliced Wasserstein · OkLab (k=12) vs Sliced Wasserstein · OkLab: only first right 33, only second right 8, p = 0.000
- Sliced Wasserstein · OkLab (k=12) vs Sliced Wasserstein · CIELAB (k=6): only first right 3, only second right 5, p = 0.727
- Sliced Wasserstein · OkLab (k=12) vs Sliced Wasserstein · CIELAB: only first right 9, only second right 4, p = 0.267
- Sliced Wasserstein · OkLab (k=12) vs Palette EMD (CIEDE2000) · CIELAB: only first right 17, only second right 6, p = 0.035
