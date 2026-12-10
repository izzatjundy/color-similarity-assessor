# Evaluation summary

Raters: anella, izzat, shafa. Agreement = share of non-tie answers a metric matches; brackets are 95% Wilson intervals.

## Humans

- anella (photographer, 2 y): 220 answers, 0 ties, self-consistency on repeats 90.0% [70%–97%], n=20
- izzat (colorist, 10 y): 220 answers, 0 ties, self-consistency on repeats 95.0% [76%–99%], n=20
- shafa (designer, 6 y): 220 answers, 0 ties, self-consistency on repeats 85.0% [64%–95%], n=20
- **Human reference** (rater vs rater, pooled over all pairs): **72.7% [69%–76%]**, n=600
  - anella vs izzat: 76.0% [70%–81%]
  - anella vs shafa: 71.5% [65%–77%]
  - izzat vs shafa: 70.5% [64%–76%]

## A. Plain metrics (each space as defined, k = 1)

| Metric | anella | izzat | shafa | pooled | consensus |
|---|---|---|---|---|---|
| Tone+chroma+hue (fitted) · OkLab | 75.0% [69%–80%] | 75.0% [69%–80%] | 68.0% [61%–74%] | 71.2% [67%–75%] | 86.4% [79%–91%] |
| Sliced Wasserstein · CIELAB | 71.5% [65%–77%] | 71.5% [65%–77%] | 72.0% [65%–78%] | 71.7% [68%–75%] | 85.6% [78%–91%] |
| Tonal ranges · CIELAB | 73.5% [67%–79%] | 70.5% [64%–76%] | 70.0% [63%–76%] | 71.3% [68%–75%] | 84.7% [77%–90%] |
| Palette EMD · CIELAB | 71.0% [64%–77%] | 71.0% [64%–77%] | 72.5% [66%–78%] | 71.5% [68%–75%] | 84.7% [77%–90%] |
| Mean/std · CIELAB | 70.5% [64%–76%] | 68.5% [62%–75%] | 72.0% [65%–78%] | 70.3% [67%–74%] | 83.1% [75%–89%] |
| Palette EMD (CIEDE2000) · CIELAB | 67.0% [60%–73%] | 70.0% [63%–76%] | 68.5% [62%–75%] | 68.5% [65%–72%] | 80.5% [72%–87%] |
| Color moments · CIELAB | 67.0% [60%–73%] | 66.0% [59%–72%] | 68.5% [62%–75%] | 67.2% [63%–71%] | 79.7% [72%–86%] |
| Neutral cast · CIELAB | 68.0% [61%–74%] | 69.0% [62%–75%] | 64.5% [58%–71%] | 67.2% [63%–71%] | 79.7% [72%–86%] |
| Histogram int. · RGB | 66.0% [59%–72%] | 69.0% [62%–75%] | 67.5% [61%–74%] | 67.5% [64%–71%] | 78.8% [71%–85%] |
| Histogram int. · OkLab | 66.5% [60%–73%] | 68.5% [62%–75%] | 69.0% [62%–75%] | 68.0% [64%–72%] | 78.8% [71%–85%] |
| Neutral cast · OkLab | 68.0% [61%–74%] | 67.0% [60%–73%] | 64.5% [58%–71%] | 66.5% [63%–70%] | 78.8% [71%–85%] |
| Chroma only · OkLab | 71.5% [65%–77%] | 66.5% [60%–73%] | 61.0% [54%–67%] | 66.3% [62%–70%] | 76.3% [68%–83%] |
| Histogram int. · CIELAB | 65.5% [59%–72%] | 65.5% [59%–72%] | 62.0% [55%–68%] | 64.3% [60%–68%] | 72.9% [64%–80%] |
| Color moments · OkLab | 62.0% [55%–68%] | 63.0% [56%–69%] | 64.5% [58%–71%] | 63.2% [59%–67%] | 72.0% [63%–79%] |
| Mean/std · RGB | 63.0% [56%–69%] | 62.0% [55%–68%] | 63.5% [57%–70%] | 62.8% [59%–67%] | 71.2% [62%–79%] |
| Mean/std · OkLab | 62.0% [55%–68%] | 63.0% [56%–69%] | 61.5% [55%–68%] | 62.2% [58%–66%] | 70.3% [62%–78%] |
| Palette EMD · RGB | 63.0% [56%–69%] | 60.0% [53%–67%] | 63.5% [57%–70%] | 62.2% [58%–66%] | 69.5% [61%–77%] |
| Sliced Wasserstein · RGB | 58.5% [52%–65%] | 58.5% [52%–65%] | 63.0% [56%–69%] | 60.0% [56%–64%] | 67.8% [59%–76%] |
| Sliced Wasserstein · OkLab | 62.5% [56%–69%] | 60.5% [54%–67%] | 60.0% [53%–67%] | 61.0% [57%–65%] | 67.8% [59%–76%] |
| Tonal ranges · OkLab | 59.5% [53%–66%] | 59.5% [53%–66%] | 60.0% [53%–67%] | 59.7% [56%–64%] | 66.1% [57%–74%] |
| Color moments · RGB | 58.0% [51%–65%] | 56.0% [49%–63%] | 60.5% [54%–67%] | 58.2% [54%–62%] | 65.3% [56%–73%] |
| Palette EMD · OkLab | 59.5% [53%–66%] | 60.5% [54%–67%] | 58.0% [51%–65%] | 59.3% [55%–63%] | 65.3% [56%–73%] |
| Hue only · OkLab | 54.0% [47%–61%] | 61.0% [54%–67%] | 60.5% [54%–67%] | 58.5% [55%–62%] | 64.4% [55%–72%] |
| Tone only · OkLab | 58.0% [51%–65%] | 58.0% [51%–65%] | 55.5% [49%–62%] | 57.2% [53%–61%] | 61.9% [53%–70%] |

Consensus = the 118 questions where at least 75% of raters agree.

## B. Held-out chroma weight (leave one rater out: k chosen on all other raters)

| Metric | Tuned on → tested on | k | Plain (k=1) | Weighted | Gain |
|---|---|---|---|---|---|
| Mean/std · CIELAB | others → anella | 3 | 70.5% [64%–76%] | 72.5% [66%–78%] | +2.0% |
| Mean/std · CIELAB | others → izzat | 3 | 68.5% [62%–75%] | 74.5% [68%–80%] | +6.0% |
| Mean/std · CIELAB | others → shafa | 2 | 72.0% [65%–78%] | 71.0% [64%–77%] | -1.0% |
| Color moments · CIELAB | others → anella | 8 | 67.0% [60%–73%] | 65.5% [59%–72%] | -1.5% |
| Color moments · CIELAB | others → izzat | 1.5 | 66.0% [59%–72%] | 70.0% [63%–76%] | +4.0% |
| Color moments · CIELAB | others → shafa | 1.5 | 68.5% [62%–75%] | 69.5% [63%–75%] | +1.0% |
| Tonal ranges · CIELAB | others → anella | 1.5 | 73.5% [67%–79%] | 73.0% [66%–79%] | -0.5% |
| Tonal ranges · CIELAB | others → izzat | 1 | 70.5% [64%–76%] | 70.5% [64%–76%] | +0.0% |
| Tonal ranges · CIELAB | others → shafa | 1.5 | 70.0% [63%–76%] | 68.5% [62%–75%] | -1.5% |
| Neutral cast · CIELAB | others → anella | 1 | 68.0% [61%–74%] | 68.0% [61%–74%] | +0.0% |
| Neutral cast · CIELAB | others → izzat | 1 | 69.0% [62%–75%] | 69.0% [62%–75%] | +0.0% |
| Neutral cast · CIELAB | others → shafa | 1 | 64.5% [58%–71%] | 64.5% [58%–71%] | +0.0% |
| Sliced Wasserstein · CIELAB | others → anella | 4 | 71.5% [65%–77%] | 73.5% [67%–79%] | +2.0% |
| Sliced Wasserstein · CIELAB | others → izzat | 1.5 | 71.5% [65%–77%] | 73.0% [66%–79%] | +1.5% |
| Sliced Wasserstein · CIELAB | others → shafa | 6 | 72.0% [65%–78%] | 72.0% [65%–78%] | +0.0% |
| Palette EMD · CIELAB | others → anella | 6 | 71.0% [64%–77%] | 71.0% [64%–77%] | +0.0% |
| Palette EMD · CIELAB | others → izzat | 2 | 71.0% [64%–77%] | 73.0% [66%–79%] | +2.0% |
| Palette EMD · CIELAB | others → shafa | 6 | 72.5% [66%–78%] | 72.5% [66%–78%] | +0.0% |
| Mean/std · OkLab | others → anella | 12 | 62.0% [55%–68%] | 70.5% [64%–76%] | +8.5% |
| Mean/std · OkLab | others → izzat | 4 | 63.0% [56%–69%] | 72.0% [65%–78%] | +9.0% |
| Mean/std · OkLab | others → shafa | 12 | 61.5% [55%–68%] | 71.0% [64%–77%] | +9.5% |
| Color moments · OkLab | others → anella | 8 | 62.0% [55%–68%] | 65.5% [59%–72%] | +3.5% |
| Color moments · OkLab | others → izzat | 6 | 63.0% [56%–69%] | 71.5% [65%–77%] | +8.5% |
| Color moments · OkLab | others → shafa | 6 | 64.5% [58%–71%] | 70.0% [63%–76%] | +5.5% |
| Tonal ranges · OkLab | others → anella | 6 | 59.5% [53%–66%] | 72.5% [66%–78%] | +13.0% |
| Tonal ranges · OkLab | others → izzat | 4 | 59.5% [53%–66%] | 70.5% [64%–76%] | +11.0% |
| Tonal ranges · OkLab | others → shafa | 6 | 60.0% [53%–67%] | 69.0% [62%–75%] | +9.0% |
| Neutral cast · OkLab | others → anella | 1 | 68.0% [61%–74%] | 68.0% [61%–74%] | +0.0% |
| Neutral cast · OkLab | others → izzat | 1 | 67.0% [60%–73%] | 67.0% [60%–73%] | +0.0% |
| Neutral cast · OkLab | others → shafa | 1 | 64.5% [58%–71%] | 64.5% [58%–71%] | +0.0% |
| Sliced Wasserstein · OkLab | others → anella | 12 | 62.5% [56%–69%] | 72.5% [66%–78%] | +10.0% |
| Sliced Wasserstein · OkLab | others → izzat | 4 | 60.5% [54%–67%] | 72.0% [65%–78%] | +11.5% |
| Sliced Wasserstein · OkLab | others → shafa | 12 | 60.0% [53%–67%] | 72.0% [65%–78%] | +12.0% |
| Palette EMD · OkLab | others → anella | 8 | 59.5% [53%–66%] | 70.5% [64%–76%] | +11.0% |
| Palette EMD · OkLab | others → izzat | 4 | 60.5% [54%–67%] | 72.0% [65%–78%] | +11.5% |
| Palette EMD · OkLab | others → shafa | 6 | 58.0% [51%–65%] | 72.5% [66%–78%] | +14.5% |
| Palette EMD (CIEDE2000) · CIELAB | others → anella | 2 | 67.0% [60%–73%] | 72.5% [66%–78%] | +5.5% |
| Palette EMD (CIEDE2000) · CIELAB | others → izzat | 1.5 | 70.0% [63%–76%] | 72.5% [66%–78%] | +2.5% |
| Palette EMD (CIEDE2000) · CIELAB | others → shafa | 2 | 68.5% [62%–75%] | 72.0% [65%–78%] | +3.5% |
| Tone+chroma+hue (fitted) · OkLab | others → anella | – | – | 73.0% [66%–79%] | – |
| Tone+chroma+hue (fitted) · OkLab | others → izzat | – | – | 71.0% [64%–77%] | – |
| Tone+chroma+hue (fitted) · OkLab | others → shafa | – | – | 69.0% [62%–75%] | – |

## C. Agreement vs chroma weight k (pooled, in-sample sensitivity)

| Metric | k=1 | k=1.5 | k=2 | k=3 | k=4 | k=6 | k=8 | k=12 |
|---|---|---|---|---|---|---|---|---|
| Mean/std · CIELAB | 70.3% | 72.3% | 72.7% | 73.3% | 72.8% | 72.3% | 71.8% | 71.5% |
| Color moments · CIELAB | 67.2% | 69.8% | 69.5% | 69.3% | 69.0% | 68.8% | 69.3% | 69.2% |
| Tonal ranges · CIELAB | 71.3% | 71.5% | 71.3% | 71.0% | 70.5% | 70.7% | 70.2% | 70.2% |
| Neutral cast · CIELAB | 67.2% | 67.2% | 67.2% | 67.2% | 67.2% | 67.2% | 67.2% | 67.2% |
| Sliced Wasserstein · CIELAB | 71.7% | 73.2% | 73.0% | 73.3% | 74.0% | 74.0% | 73.0% | 73.0% |
| Palette EMD · CIELAB | 71.5% | 71.3% | 72.5% | 71.7% | 73.0% | 73.2% | 72.0% | 71.2% |
| Mean/std · OkLab | 62.2% | 62.7% | 65.0% | 69.7% | 72.2% | 71.7% | 71.7% | 72.0% |
| Color moments · OkLab | 63.2% | 63.8% | 64.0% | 66.3% | 67.5% | 70.0% | 69.3% | 68.7% |
| Tonal ranges · OkLab | 59.7% | 61.3% | 66.0% | 70.5% | 71.0% | 71.7% | 70.5% | 70.7% |
| Neutral cast · OkLab | 66.5% | 66.5% | 66.5% | 66.5% | 66.5% | 66.5% | 66.5% | 66.5% |
| Sliced Wasserstein · OkLab | 61.0% | 63.0% | 66.7% | 70.8% | 72.2% | 72.8% | 72.7% | 73.3% |
| Palette EMD · OkLab | 59.3% | 63.5% | 65.3% | 68.7% | 72.2% | 72.5% | 72.3% | 71.2% |
| Palette EMD (CIEDE2000) · CIELAB | 68.5% | 72.3% | 73.0% | 71.8% | 70.2% | 70.7% | 71.2% | 71.7% |

## D. Breakdown (pooled answers; weighted k chosen on pooled answers, in-sample)

| Metric | cross_mood | same_image | random | easy (fast) | hard (slow) |
|---|---|---|---|---|---|
| Sliced Wasserstein · OkLab | 56.2% | 67.8% | 60.6% | 65.7% | 56.3% |
| Sliced Wasserstein · OkLab (k=12) | 72.5% | 75.6% | 72.2% | 81.7% | 65.0% |
| Sliced Wasserstein · CIELAB | 68.3% | 74.4% | 73.3% | 77.3% | 66.0% |
| Sliced Wasserstein · CIELAB (k=4) | 72.9% | 75.6% | 73.9% | 82.7% | 65.3% |
| Palette EMD (CIEDE2000) · CIELAB | 64.2% | 72.8% | 70.0% | 74.3% | 62.7% |
| *Human reference* | 72.5% | 73.3% | 72.2% | 83.3% | 62.0% |
| n (answers) | 240 | 180 | 180 | 300 | 300 |

## E. Paired comparisons on consensus (exact McNemar)

- Sliced Wasserstein · OkLab (k=12) vs Sliced Wasserstein · OkLab: only first right 27, only second right 2, p = 0.000
- Sliced Wasserstein · OkLab (k=12) vs Sliced Wasserstein · CIELAB (k=4): only first right 1, only second right 3, p = 0.625
- Sliced Wasserstein · OkLab (k=12) vs Sliced Wasserstein · CIELAB: only first right 5, only second right 1, p = 0.219
- Sliced Wasserstein · OkLab (k=12) vs Palette EMD (CIEDE2000) · CIELAB: only first right 11, only second right 1, p = 0.006
