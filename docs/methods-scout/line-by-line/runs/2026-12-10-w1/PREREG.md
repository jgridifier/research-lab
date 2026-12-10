# PREREG: W1 calculation-link reconciliation + gross-error detection on SEC FS&N
Registered: 2026-12-10, before any W1 result was computed. (The only thing computed earlier was a descriptive balance check on Oct 2026, which found 97.8% of complete parent=Σchildren checks balanced; see feasibility_2026_10.txt.)
Author: Quant · QR, for Jared (jgridifier). Research only.

## Method
Citations: Crowe (1996) *Data reconciliation: progress and challenges*, J. Process Control, https://doi.org/10.1016/0959-1524(96)00012-1, and Bates et al. (2023) *Testing for outliers with conformal p-values*, Ann. Stat., https://arxiv.org/abs/2104.08279.

- **Unit:** one "equation" = one filing (adsh) × calc group × parent tag × context (ddate, qtrs), restricted to non-dimensional USD facts with iprx = 0 and no coreg, where the parent and all children are reported. Weights come from `cal.tsv` column `negative` (it holds ±1).
- **Graph:** each filing × context gives a constraint matrix A (rows = equations) over its line items x, with constraint Ax = 0 written as parent − Σ w·child = 0.
- **Noise model:** σ_j² = s_tag² · h_j²/3 with h_j = 0.5·10^(−dcml_j), i.e. rounding variance scaled by a per-tag factor s_tag. s_tag is learned on the training months (median-based robust estimate, floored at 1), with s = 1 for tags not seen in training.
- **Reconciliation:** WLS gives x̂ = y − ΣAᵀ(AΣAᵀ)⁺Ay. The global statistic is γ = rᵀ(AΣAᵀ)⁺r with r = Ay, compared with χ²_rank. The measurement test is z_j = |(ΣAᵀ(AΣAᵀ)⁺r)_j| / sqrt((ΣAᵀ(AΣAᵀ)⁺AΣ)_jj). The predicted wrong line is argmax z_j; ties are broken uniformly at random (seeded), and a tie is counted as non-identifiable.
- **Conformal FDR:** the filing-context score is S = max_j z_j. Calibration set = clean, balanced filing-contexts from the training months. Conformal p-value p = (1 + #{cal ≥ S})/(n_cal + 1), then BH at q = 0.05 across test filing-contexts.

## Data and walk-forward
- SEC Financial Statement & Notes monthly files 2026_08, 2026_09 (train: noise scales s_tag and the calibration set) and 2026_10 (test).
- **Clean set** = filing-contexts where every complete equation balances within max($1, 1 bp of the parent), with at least 1 equation.
- No October data is used for training or calibration.

## Experiment
**(a) Planted single errors** on October clean filing-contexts, one error per filing-context. Seed 20261210; four types, each applied to a uniformly chosen line that appears in ≥ 1 equation:
1. digit transposition (swap two adjacent non-zero-differing digits of the integer part at the reported precision);
2. sign flip;
3. ×1000 scale slip;
4. dropped child (value set to 0; applied only to child-role lines).

The task is to name the corrupted line (top-1).

**(b) Real breaks:** describe the distribution of γ, the flags and the predicted lines on naturally inconsistent October filings. The hand-labelling of 50 is deferred and reported as unfinished if not done.

## Baselines
- **B0** random line among those in violated equations.
- **B1** largest-|value| line in the most-violated equation (by |residual|), which in practice is usually the parent.
- **B2** Isolation Forest (sklearn, 200 trees, seed fixed) on per-line features [log10|value|, sign, log-ratio to the same tag's training-month median |value| (0 if unseen), role is_parent, number of equations]. Pick the most anomalous line in the filing-context.
- **B3** Benford first-digit χ² per filing. This is filing-level only, so it is reported for detection (flag rate on clean vs planted), not localisation.

## Nulls
- **N1** clean October filing-contexts with no planted error: filing-level false-flag rate after BH.
- **N2** scrambled links: on planted data, rebuild A with child tags permuted at random within the filing (equation sizes and parents kept), then run the same pipeline. Expect localisation to collapse toward B0.
- **N3** rounding-only perturbation: perturb each line uniformly within ±h_j (no planted error). Must not flag.

## Pre-registered success criteria (all must hold for "pass")
- **C1** top-1 localisation accuracy ≥ 0.80, averaged over the 4 error types (equal weight).
- **C2** C1 accuracy ≥ B1 accuracy + 0.25 (absolute).
- **C3** beats B2 (Isolation Forest) on every one of the 4 types.
- **C4** N1 filing-level false-flag rate ≤ 0.05 at BH q = 0.05.
- **C5** N2 accuracy within 0.05 of B0 accuracy (shows the graph carries the signal).
- **C6** N3 flag rate ≤ 0.05.
- **C7** a full October month runs in < 60 s single-threaded Python (reconcile + tests, excluding I/O).

Also reported, with no pass threshold: the share of planted errors that are non-identifiable (a corrupted line in a 1-child equation, or exact ties), and accuracy restricted to identifiable cases.

## Deviations policy
Any change after results are seen is logged in README.md under "Deviations", together with the original-spec result.
