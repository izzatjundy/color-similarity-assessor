# Evaluation summary

Raters: anella, fathir, izzat, reisya, shafa. Agreement = share of non-tie answers a metric matches; brackets are 95% Wilson intervals.

## Humans

- anella (photographer, 2 y): 220 answers, 0 ties, self-consistency on repeats 90.0% [70%–97%], n=20
- fathir (photographer, 7 y): 220 answers, 2 ties, self-consistency on repeats 80.0% [58%–92%], n=20
- izzat (colorist, 10 y): 220 answers, 0 ties, self-consistency on repeats 95.0% [76%–99%], n=20
- reisya (designer, 3 y): 220 answers, 0 ties, self-consistency on repeats 75.0% [53%–89%], n=20
- shafa (designer, 6 y): 220 answers, 0 ties, self-consistency on repeats 85.0% [64%–95%], n=20
- **Human reference** (rater vs rater, pooled over all pairs): **68.3% [66%–70%]**, n=1992
  - anella vs fathir: 66.2% [59%–72%]
  - anella vs izzat: 76.0% [70%–81%]
  - anella vs reisya: 68.0% [61%–74%]
  - anella vs shafa: 71.5% [65%–77%]
  - fathir vs izzat: 62.6% [56%–69%]
  - fathir vs reisya: 63.1% [56%–70%]
  - fathir vs shafa: 65.2% [58%–71%]
  - izzat vs reisya: 69.0% [62%–75%]
  - izzat vs shafa: 70.5% [64%–76%]
  - reisya vs shafa: 70.5% [64%–76%]

## A. Plain metrics (each space as defined, k = 1)

| Metric | anella | fathir | izzat | reisya | shafa | pooled | consensus |
|---|---|---|---|---|---|---|---|
| Palette EMD · CIELAB | 71.0% [64%–77%] | 62.1% [55%–69%] | 71.0% [64%–77%] | 70.0% [63%–76%] | 72.5% [66%–78%] | 69.3% [66%–72%] | 82.9% [76%–88%] |
| Tonal ranges · CIELAB | 73.5% [67%–79%] | 63.6% [57%–70%] | 70.5% [64%–76%] | 69.5% [63%–75%] | 70.0% [63%–76%] | 69.4% [67%–72%] | 82.1% [75%–88%] |
| Mean/std · CIELAB | 70.5% [64%–76%] | 60.6% [54%–67%] | 68.5% [62%–75%] | 69.5% [63%–75%] | 72.0% [65%–78%] | 68.2% [65%–71%] | 81.4% [74%–87%] |
| Sliced Wasserstein · CIELAB | 71.5% [65%–77%] | 60.6% [54%–67%] | 71.5% [65%–77%] | 66.5% [60%–73%] | 72.0% [65%–78%] | 68.4% [65%–71%] | 80.7% [73%–86%] |
| Tone+chroma+hue (fitted) · OkLab | 75.0% [69%–80%] | 64.1% [57%–70%] | 75.0% [69%–80%] | 71.0% [64%–77%] | 68.0% [61%–74%] | 69.0% [66%–72%] | 78.6% [71%–85%] |
| Histogram int. · OkLab | 66.5% [60%–73%] | 67.7% [61%–74%] | 68.5% [62%–75%] | 65.5% [59%–72%] | 69.0% [62%–75%] | 67.4% [64%–70%] | 77.1% [70%–83%] |
| Color moments · CIELAB | 67.0% [60%–73%] | 63.1% [56%–70%] | 66.0% [59%–72%] | 64.0% [57%–70%] | 68.5% [62%–75%] | 65.7% [63%–69%] | 75.7% [68%–82%] |
| Palette EMD (CIEDE2000) · CIELAB | 67.0% [60%–73%] | 58.1% [51%–65%] | 70.0% [63%–76%] | 64.0% [57%–70%] | 68.5% [62%–75%] | 65.5% [63%–68%] | 75.7% [68%–82%] |
| Histogram int. · RGB | 66.0% [59%–72%] | 62.6% [56%–69%] | 69.0% [62%–75%] | 66.0% [59%–72%] | 67.5% [61%–74%] | 66.2% [63%–69%] | 75.0% [67%–81%] |
| Neutral cast · CIELAB | 68.0% [61%–74%] | 62.6% [56%–69%] | 69.0% [62%–75%] | 62.0% [55%–68%] | 64.5% [58%–71%] | 65.2% [62%–68%] | 74.3% [66%–81%] |
| Neutral cast · OkLab | 68.0% [61%–74%] | 60.6% [54%–67%] | 67.0% [60%–73%] | 64.0% [57%–70%] | 64.5% [58%–71%] | 64.8% [62%–68%] | 73.6% [66%–80%] |
| Chroma only · OkLab | 71.5% [65%–77%] | 63.6% [57%–70%] | 66.5% [60%–73%] | 62.5% [56%–69%] | 61.0% [54%–67%] | 65.0% [62%–68%] | 72.9% [65%–80%] |
| Histogram int. · CIELAB | 65.5% [59%–72%] | 61.1% [54%–68%] | 65.5% [59%–72%] | 62.5% [56%–69%] | 62.0% [55%–68%] | 63.3% [60%–66%] | 71.4% [63%–78%] |
| Mean/std · RGB | 63.0% [56%–69%] | 58.1% [51%–65%] | 62.0% [55%–68%] | 60.0% [53%–67%] | 63.5% [57%–70%] | 61.3% [58%–64%] | 69.3% [61%–76%] |
| Palette EMD · RGB | 63.0% [56%–69%] | 60.1% [53%–67%] | 60.0% [53%–67%] | 59.0% [52%–66%] | 63.5% [57%–70%] | 61.1% [58%–64%] | 69.3% [61%–76%] |
| Mean/std · OkLab | 62.0% [55%–68%] | 58.1% [51%–65%] | 63.0% [56%–69%] | 58.0% [51%–65%] | 61.5% [55%–68%] | 60.5% [57%–64%] | 67.9% [60%–75%] |
| Color moments · OkLab | 62.0% [55%–68%] | 58.1% [51%–65%] | 63.0% [56%–69%] | 59.0% [52%–66%] | 64.5% [58%–71%] | 61.3% [58%–64%] | 67.9% [60%–75%] |
| Sliced Wasserstein · RGB | 58.5% [52%–65%] | 60.6% [54%–67%] | 58.5% [52%–65%] | 57.5% [51%–64%] | 63.0% [56%–69%] | 59.6% [57%–63%] | 65.7% [58%–73%] |
| Sliced Wasserstein · OkLab | 62.5% [56%–69%] | 58.6% [52%–65%] | 60.5% [54%–67%] | 56.5% [50%–63%] | 60.0% [53%–67%] | 59.6% [57%–63%] | 65.7% [58%–73%] |
| Tonal ranges · OkLab | 59.5% [53%–66%] | 58.6% [52%–65%] | 59.5% [53%–66%] | 55.5% [49%–62%] | 60.0% [53%–67%] | 58.6% [56%–62%] | 64.3% [56%–72%] |
| Palette EMD · OkLab | 59.5% [53%–66%] | 57.6% [51%–64%] | 60.5% [54%–67%] | 56.5% [50%–63%] | 58.0% [51%–65%] | 58.4% [55%–61%] | 63.6% [55%–71%] |
| Hue only · OkLab | 54.0% [47%–61%] | 48.0% [41%–55%] | 61.0% [54%–67%] | 59.0% [52%–66%] | 60.5% [54%–67%] | 56.5% [53%–60%] | 60.7% [52%–68%] |
| Color moments · RGB | 58.0% [51%–65%] | 55.1% [48%–62%] | 56.0% [49%–63%] | 58.0% [51%–65%] | 60.5% [54%–67%] | 57.5% [54%–61%] | 60.0% [52%–68%] |
| Tone only · OkLab | 58.0% [51%–65%] | 56.1% [49%–63%] | 58.0% [51%–65%] | 52.0% [45%–59%] | 55.5% [49%–62%] | 55.9% [53%–59%] | 60.0% [52%–68%] |

Consensus = the 140 questions where at least 75% of raters agree.

## B. Held-out chroma weight (leave one rater out: k chosen on all other raters)

| Metric | Tuned on → tested on | k | Plain (k=1) | Weighted | Gain |
|---|---|---|---|---|---|
| Mean/std · CIELAB | others → anella | 3 | 70.5% [64%–76%] | 72.5% [66%–78%] | +2.0% |
| Mean/std · CIELAB | others → fathir | 3 | 60.6% [54%–67%] | 62.1% [55%–69%] | +1.5% |
| Mean/std · CIELAB | others → izzat | 3 | 68.5% [62%–75%] | 74.5% [68%–80%] | +6.0% |
| Mean/std · CIELAB | others → reisya | 3 | 69.5% [63%–75%] | 71.5% [65%–77%] | +2.0% |
| Mean/std · CIELAB | others → shafa | 3 | 72.0% [65%–78%] | 73.0% [66%–79%] | +1.0% |
| Color moments · CIELAB | others → anella | 3 | 67.0% [60%–73%] | 66.5% [60%–73%] | -0.5% |
| Color moments · CIELAB | others → fathir | 1.5 | 63.1% [56%–70%] | 62.1% [55%–69%] | -1.0% |
| Color moments · CIELAB | others → izzat | 1.5 | 66.0% [59%–72%] | 70.0% [63%–76%] | +4.0% |
| Color moments · CIELAB | others → reisya | 1.5 | 64.0% [57%–70%] | 67.0% [60%–73%] | +3.0% |
| Color moments · CIELAB | others → shafa | 1.5 | 68.5% [62%–75%] | 69.5% [63%–75%] | +1.0% |
| Tonal ranges · CIELAB | others → anella | 2 | 73.5% [67%–79%] | 72.5% [66%–78%] | -1.0% |
| Tonal ranges · CIELAB | others → fathir | 1 | 63.6% [57%–70%] | 63.6% [57%–70%] | +0.0% |
| Tonal ranges · CIELAB | others → izzat | 1 | 70.5% [64%–76%] | 70.5% [64%–76%] | +0.0% |
| Tonal ranges · CIELAB | others → reisya | 1 | 69.5% [63%–75%] | 69.5% [63%–75%] | +0.0% |
| Tonal ranges · CIELAB | others → shafa | 2 | 70.0% [63%–76%] | 68.0% [61%–74%] | -2.0% |
| Neutral cast · CIELAB | others → anella | 1 | 68.0% [61%–74%] | 68.0% [61%–74%] | +0.0% |
| Neutral cast · CIELAB | others → fathir | 1 | 62.6% [56%–69%] | 62.6% [56%–69%] | +0.0% |
| Neutral cast · CIELAB | others → izzat | 1 | 69.0% [62%–75%] | 69.0% [62%–75%] | +0.0% |
| Neutral cast · CIELAB | others → reisya | 1 | 62.0% [55%–68%] | 62.0% [55%–68%] | +0.0% |
| Neutral cast · CIELAB | others → shafa | 1 | 64.5% [58%–71%] | 64.5% [58%–71%] | +0.0% |
| Sliced Wasserstein · CIELAB | others → anella | 6 | 71.5% [65%–77%] | 73.5% [67%–79%] | +2.0% |
| Sliced Wasserstein · CIELAB | others → fathir | 4 | 60.6% [54%–67%] | 61.1% [54%–68%] | +0.5% |
| Sliced Wasserstein · CIELAB | others → izzat | 1.5 | 71.5% [65%–77%] | 73.0% [66%–79%] | +1.5% |
| Sliced Wasserstein · CIELAB | others → reisya | 6 | 66.5% [60%–73%] | 71.5% [65%–77%] | +5.0% |
| Sliced Wasserstein · CIELAB | others → shafa | 6 | 72.0% [65%–78%] | 72.0% [65%–78%] | +0.0% |
| Palette EMD · CIELAB | others → anella | 4 | 71.0% [64%–77%] | 71.5% [65%–77%] | +0.5% |
| Palette EMD · CIELAB | others → fathir | 4 | 62.1% [55%–69%] | 62.6% [56%–69%] | +0.5% |
| Palette EMD · CIELAB | others → izzat | 4 | 71.0% [64%–77%] | 74.5% [68%–80%] | +3.5% |
| Palette EMD · CIELAB | others → reisya | 4 | 70.0% [63%–76%] | 73.5% [67%–79%] | +3.5% |
| Palette EMD · CIELAB | others → shafa | 4 | 72.5% [66%–78%] | 73.0% [66%–79%] | +0.5% |
| Mean/std · OkLab | others → anella | 4 | 62.0% [55%–68%] | 72.0% [65%–78%] | +10.0% |
| Mean/std · OkLab | others → fathir | 4 | 58.1% [51%–65%] | 63.1% [56%–70%] | +5.1% |
| Mean/std · OkLab | others → izzat | 4 | 63.0% [56%–69%] | 72.0% [65%–78%] | +9.0% |
| Mean/std · OkLab | others → reisya | 4 | 58.0% [51%–65%] | 71.0% [64%–77%] | +13.0% |
| Mean/std · OkLab | others → shafa | 4 | 61.5% [55%–68%] | 72.5% [66%–78%] | +11.0% |
| Color moments · OkLab | others → anella | 8 | 62.0% [55%–68%] | 65.5% [59%–72%] | +3.5% |
| Color moments · OkLab | others → fathir | 6 | 58.1% [51%–65%] | 59.6% [53%–66%] | +1.5% |
| Color moments · OkLab | others → izzat | 6 | 63.0% [56%–69%] | 71.5% [65%–77%] | +8.5% |
| Color moments · OkLab | others → reisya | 6 | 59.0% [52%–66%] | 63.5% [57%–70%] | +4.5% |
| Color moments · OkLab | others → shafa | 6 | 64.5% [58%–71%] | 70.0% [63%–76%] | +5.5% |
| Tonal ranges · OkLab | others → anella | 8 | 59.5% [53%–66%] | 70.0% [63%–76%] | +10.5% |
| Tonal ranges · OkLab | others → fathir | 6 | 58.6% [52%–65%] | 63.6% [57%–70%] | +5.1% |
| Tonal ranges · OkLab | others → izzat | 4 | 59.5% [53%–66%] | 70.5% [64%–76%] | +11.0% |
| Tonal ranges · OkLab | others → reisya | 6 | 55.5% [49%–62%] | 68.5% [62%–75%] | +13.0% |
| Tonal ranges · OkLab | others → shafa | 6 | 60.0% [53%–67%] | 69.0% [62%–75%] | +9.0% |
| Neutral cast · OkLab | others → anella | 1 | 68.0% [61%–74%] | 68.0% [61%–74%] | +0.0% |
| Neutral cast · OkLab | others → fathir | 1 | 60.6% [54%–67%] | 60.6% [54%–67%] | +0.0% |
| Neutral cast · OkLab | others → izzat | 1 | 67.0% [60%–73%] | 67.0% [60%–73%] | +0.0% |
| Neutral cast · OkLab | others → reisya | 1 | 64.0% [57%–70%] | 64.0% [57%–70%] | +0.0% |
| Neutral cast · OkLab | others → shafa | 1 | 64.5% [58%–71%] | 64.5% [58%–71%] | +0.0% |
| Sliced Wasserstein · OkLab | others → anella | 8 | 62.5% [56%–69%] | 71.5% [65%–77%] | +9.0% |
| Sliced Wasserstein · OkLab | others → fathir | 12 | 58.6% [52%–65%] | 63.1% [56%–70%] | +4.5% |
| Sliced Wasserstein · OkLab | others → izzat | 8 | 60.5% [54%–67%] | 75.5% [69%–81%] | +15.0% |
| Sliced Wasserstein · OkLab | others → reisya | 12 | 56.5% [50%–63%] | 70.5% [64%–76%] | +14.0% |
| Sliced Wasserstein · OkLab | others → shafa | 8 | 60.0% [53%–67%] | 71.0% [64%–77%] | +11.0% |
| Palette EMD · OkLab | others → anella | 8 | 59.5% [53%–66%] | 70.5% [64%–76%] | +11.0% |
| Palette EMD · OkLab | others → fathir | 6 | 57.6% [51%–64%] | 62.1% [55%–69%] | +4.5% |
| Palette EMD · OkLab | others → izzat | 6 | 60.5% [54%–67%] | 73.0% [66%–79%] | +12.5% |
| Palette EMD · OkLab | others → reisya | 6 | 56.5% [50%–63%] | 71.0% [64%–77%] | +14.5% |
| Palette EMD · OkLab | others → shafa | 6 | 58.0% [51%–65%] | 72.5% [66%–78%] | +14.5% |
| Palette EMD (CIEDE2000) · CIELAB | others → anella | 12 | 67.0% [60%–73%] | 69.5% [63%–75%] | +2.5% |
| Palette EMD (CIEDE2000) · CIELAB | others → fathir | 2 | 58.1% [51%–65%] | 60.1% [53%–67%] | +2.0% |
| Palette EMD (CIEDE2000) · CIELAB | others → izzat | 1.5 | 70.0% [63%–76%] | 72.5% [66%–78%] | +2.5% |
| Palette EMD (CIEDE2000) · CIELAB | others → reisya | 1.5 | 64.0% [57%–70%] | 68.5% [62%–75%] | +4.5% |
| Palette EMD (CIEDE2000) · CIELAB | others → shafa | 12 | 68.5% [62%–75%] | 70.0% [63%–76%] | +1.5% |
| Tone+chroma+hue (fitted) · OkLab | others → anella | – | – | 72.5% [66%–78%] | – |
| Tone+chroma+hue (fitted) · OkLab | others → fathir | – | – | 61.6% [55%–68%] | – |
| Tone+chroma+hue (fitted) · OkLab | others → izzat | – | – | 74.0% [68%–80%] | – |
| Tone+chroma+hue (fitted) · OkLab | others → reisya | – | – | 68.0% [61%–74%] | – |
| Tone+chroma+hue (fitted) · OkLab | others → shafa | – | – | 69.5% [63%–75%] | – |

## C. Agreement vs chroma weight k (pooled, in-sample sensitivity)

| Metric | k=1 | k=1.5 | k=2 | k=3 | k=4 | k=6 | k=8 | k=12 |
|---|---|---|---|---|---|---|---|---|
| Mean/std · CIELAB | 68.2% | 70.2% | 70.2% | 70.7% | 70.2% | 70.1% | 70.0% | 69.8% |
| Color moments · CIELAB | 65.7% | 67.7% | 67.5% | 67.6% | 67.2% | 66.7% | 67.0% | 66.7% |
| Tonal ranges · CIELAB | 69.4% | 69.1% | 69.4% | 69.4% | 68.8% | 68.9% | 68.8% | 68.8% |
| Neutral cast · CIELAB | 65.2% | 65.2% | 65.2% | 65.2% | 65.2% | 65.2% | 65.2% | 65.2% |
| Sliced Wasserstein · CIELAB | 68.4% | 70.5% | 70.6% | 70.7% | 70.9% | 71.0% | 70.4% | 70.0% |
| Palette EMD · CIELAB | 69.3% | 69.2% | 69.7% | 69.8% | 71.0% | 70.9% | 69.8% | 69.3% |
| Mean/std · OkLab | 60.5% | 60.6% | 62.4% | 67.8% | 70.1% | 69.8% | 69.7% | 69.7% |
| Color moments · OkLab | 61.3% | 61.3% | 61.6% | 64.0% | 65.3% | 66.6% | 66.5% | 66.3% |
| Tonal ranges · OkLab | 58.6% | 60.0% | 64.6% | 68.9% | 69.2% | 69.4% | 69.1% | 69.0% |
| Neutral cast · OkLab | 64.8% | 64.8% | 64.8% | 64.8% | 64.8% | 64.8% | 64.8% | 64.8% |
| Sliced Wasserstein · OkLab | 59.6% | 60.8% | 64.0% | 67.7% | 69.1% | 70.1% | 70.7% | 70.7% |
| Palette EMD · OkLab | 58.4% | 61.9% | 63.4% | 66.6% | 69.5% | 70.1% | 69.9% | 69.2% |
| Palette EMD (CIEDE2000) · CIELAB | 65.5% | 69.6% | 69.5% | 69.0% | 68.2% | 68.7% | 69.3% | 69.6% |

## D. Breakdown (pooled answers; weighted k chosen on pooled answers, in-sample)

| Metric | cross_mood | same_image | random | easy (fast) | hard (slow) |
|---|---|---|---|---|---|
| Sliced Wasserstein · OkLab | 55.0% | 66.7% | 58.7% | 65.8% | 53.4% |
| Sliced Wasserstein · OkLab (k=8) | 70.2% | 73.0% | 69.1% | 78.6% | 62.9% |
| Sliced Wasserstein · CIELAB | 65.8% | 72.0% | 68.5% | 75.2% | 61.6% |
| Sliced Wasserstein · CIELAB (k=6) | 70.8% | 72.7% | 69.8% | 79.6% | 62.4% |
| Palette EMD (CIEDE2000) · CIELAB | 62.7% | 69.7% | 65.1% | 73.8% | 57.2% |
| *Human reference* | 67.5% | 72.0% | 65.5% | 76.0% | 60.5% |
| n (answers) | 400 | 300 | 298 | 500 | 498 |

## E. Paired comparisons on consensus (exact McNemar)

- Sliced Wasserstein · OkLab (k=8) vs Sliced Wasserstein · OkLab: only first right 32, only second right 6, p = 0.000
- Sliced Wasserstein · OkLab (k=8) vs Sliced Wasserstein · CIELAB (k=6): only first right 3, only second right 4, p = 1.000
- Sliced Wasserstein · OkLab (k=8) vs Sliced Wasserstein · CIELAB: only first right 7, only second right 2, p = 0.180
- Sliced Wasserstein · OkLab (k=8) vs Palette EMD (CIEDE2000) · CIELAB: only first right 15, only second right 3, p = 0.008
