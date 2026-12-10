# W1: calculation-link reconciliation + gross-error detection (SEC FS&N, Aug–Oct 2026)
Run 2026-12-10 · pre-registered in `PREREG.md`, which was committed (c8fdaab, 13:10 ET) before any result was computed · research only.

**In one line:** the calc linkbase detects a planted error almost perfectly (99.8% flagged, 0% false flags on clean filings). It can only *name* the wrong line when the line sits in more than one equation; then it is ~100% right. But 74% of SEC line items sit in a single shallow equation, so overall top-1 accuracy is 0.47 and **the pre-registered run fails C1, C2, C3 and C6.**

## Data
SEC Financial Statement & Notes monthly files 2026_08 and 2026_09 (train) and 2026_10 (test). Unit = filing × context (ddate, qtrs), using non-dimensional USD facts. The data is not committed; run `code/download.sh`.
- Train: 30,127 filing-contexts, 28,112 of them clean (used for conformal calibration). Test (Oct): 6,926 filing-contexts, 6,360 clean and 566 with at least one equation off by more than max($1, 1 bp).
- Planted: 25,123 single errors on the 6,360 clean October units (4 types; 311 transpositions skipped because they had no swappable digits).

## Results vs pre-registered criteria
| Criterion | Threshold | Result | Pass? |
|---|---|---|---|
| C1 top-1 localisation, mean of 4 types | ≥ 0.80 | **0.468** | ✗ |
| C2 ≥ B1 + 0.25 | ≥ 0.612 | B1 = 0.362 (W1 is +0.11) | ✗ |
| C3 beats IF on every type | all 4 | wins transposition 0.48 vs 0.05, sign 0.46 vs 0.16, ×1000 0.47 vs 0.40; **loses dropped-child 0.4621 vs 0.4629** | ✗ (by 0.0008) |
| C4 N1 clean false-flag rate (BH q = 0.05) | ≤ 0.05 | **0.000** | ✓ |
| C5 N2 scrambled links within 0.05 of B0 | abs gap ≤ 0.05 | 0.170 vs 0.205 | ✓ |
| C6 N3 rounding-only flag rate | ≤ 0.05 | **1.000** | ✗ |
| C7 full October month < 60 s | < 60 s | **0.76 s** | ✓ |

Not thresholded:
- Detection: 99.8% of planted errors are flagged at BH q = 0.05.
- Benford (B3) flags 36.2% of planted vs 36.1% of clean, so it is useless here.
- Identifiability: the true line is tied with others in 73.9% of planted cases. On the identifiable cases accuracy is **0.999–1.000** for every type.
- B1 (largest line in the worst equation) wins on ×1000 slips (0.975). A magnitude prior is the obvious complement.
- All 566 naturally broken October units are flagged (`outputs/october_broken_flags.csv`). Hand-labelling of 50 is **not done** (deferred).

## Why it failed (honest read)
1. **The structure is too shallow.** The median equation has 2 children, and most lines appear in just one equation. In a single equation the measurement test gives every line the same z, so the line can't be localised. That is a property of SEC calc linkbases, not a code bug. It is reported as 74% ties.
2. **N3 fails because real filings are *more* consistent than the rounding model assumes.** Filers compute their totals from the rounded values, so clean training filings balance exactly. The conformal calibration therefore learns "zero residual", and any synthetic rounding noise is flagged. The rounding-variance noise model is the wrong null for XBRL. The next run should model residuals as exact-or-gross (a mixture), not Gaussian rounding.

## What would win (next pre-registration, not run)
- Add a magnitude/sign prior per tag (what B1 and IF capture) to the measurement test, as a Bayesian gross-error posterior.
- Use cross-period links (same tag, prior-period value, in the same filing) as extra equations to break ties.
- Calibrate against an exact-or-gross mixture.

## Files
- `PREREG.md`: the registration.
- `code/w1.py`: the full pipeline (seed 20261210). `code/download.sh` fetches the data. `code/figure.py` draws the figure.
- `outputs/summary.json`: every number above. `outputs/planted_results.csv` has one row per planted error. `outputs/october_broken_flags.csv` covers the real breaks (public SEC data).
- `figures/localisation.png`
- `feasibility_2026_10.txt`: the descriptive check done before registration.

## Deviations
None from PREREG. One clarification: "B0 accuracy" in C5 is the expected accuracy of a random pick (1/#lines in violated equations); the realised random pick is also in `planted_results.csv`.
