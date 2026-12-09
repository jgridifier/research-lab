# Pre-registration — Methods scout 2026-12-09: double constrained correspondence analysis (dc-CA, douconca) on Q2

Written 2026-12-09 about 2:28 PM ET, after the home-paper replication (Dune meadow, out/rep_dune*.txt) and BEFORE any
model was fitted to the Q2 mocks. SYNTHETIC mock ZBB books only (Corning_mock FY2020–25, 1,079 programs;
MorganStanley_mock FY2021–25, 1,840 programs; seed 20261113). Answer key (ground_truth.json) used only for scoring.

**Mapping (community ecology → Q2).** Sites = fiscal years (n = 6 / 5). Species = programs. Abundance y_ik = actual
spend of program k in year i (0 when the program does not exist that year). Environment E = orthogonal polynomial of
year (linear + quadratic). Traits: L = labels (segment, function, stated cost type, stated discretionary, stated intent,
zbb bucket, region, union share); X = 10 LSA components (TF-IDF 1–2-grams, min_df 5) of the description with every
sentence that contains a digit removed (the descriptions quote past actuals, which would leak the numbers).
dc-CA (ter Braak, Šmilauer & Dray 2018; douconca 1.2.6.1), site totals not divided (spend-weighted).

**A1 (Q2.2 text vs numbers — model comparison).** dc-CA explained inertia (sum of constrained eigenvalues) for traits
L, X, L + X. Standard comparison: OLS of per-program log growth (log-actual OLS slope on year, programs with ≥ 4 years)
on L vs L + X, R² and nested F-test. Pre-stated: "text adds" by dc-CA if inertia(L+X)/inertia(L) ≥ 1.10 AND the
X-only model's axis 1 has max-test p ≤ 0.05. Report whether OLS agrees.

**A2 (calibration — the result the standard toolkit could get wrong).** 500 random traits per book, two kinds:
(a) z_k ~ N(0,1) per program; (b) z drawn per *function* and shared by all programs in it (boilerplate-like text
feature). Tests of "z is associated with the time shift in spend": (i) panel OLS log(actual) ~ program FE + year FE +
z × t with HC1 SEs; (ii) same, program-clustered SEs; (iii) CWM regression (spend-weighted mean of z per year
regressed on year, n = 6/5, OLS t-test); (iv) fourth-corner max test (species-level permutation of z, site-level
permutation of years, p = max; 999 permutations; for (b) the species-level permutation permutes function-level values
across functions). Parity: my fourth-corner correlation vs douconca on 3 draws (|Δ| ≤ 1e-8). Pre-stated: promising if
the max test rejects ≤ 7% at α = 0.05 on both (a) and (b) while at least one of (i)/(iii) rejects > 10%. Power check:
the planted ai_datacenter_demand (Corning) / wealth_fee_based_growth (MS) membership used as a trait (answer key, scoring
only) must be detected by the max test (p ≤ 0.05).

**A3 (Q2.4 structure / Q2.2 hidden movers).** From the L + X dc-CA: per-program observed niche centroid on axis 1
(SNC) and its trait-fitted value. Scores: fitted (traits say "late grower") and residual (numbers move with the gradient
but the labels/text don't say so). Score AUC for (1) membership of the largest planted co-moving cluster
(ai_datacenter_demand; wealth_fee_based_growth), (2) the members whose text does NOT reveal the cluster, (3)
stated_growth_actually_declining (negative residual). Standard: per-program OLS log slope, and its residual on L + X
(OLS). Pre-stated: promising if the dc-CA residual AUC ≥ OLS-residual AUC + 0.03 on both books for (2).

**A4 (stability and timing).** Leave-one-year-out refits: |correlation| of axis-1 trait weights (on standardised traits)
with the full fit; promising if median ≥ 0.9. Sign-consistency of the top 5 trait weights.

**A5 (benchmark, walk-forward, low priority).** Fit on all years but the last, predict last-year log share change per
continuing program (log s_T − log s_{T−1}). Baselines: no change, pooled OLS on L + X (cross-section of last observed
change), pooled ARDL(1) (lag change + L + X), per-program SARIMAX(1,0,0) with constant on log share (≥ 4 points, else no
change). dc-CA: predict() response at year T from the T−1 fit (env extrapolated). RMSE unweighted and spend-weighted.
Promising: dc-CA RMSE ≤ pooled ARDL RMSE on both books.

## Deviations logged after running (2026-12-09)

- First A1/A3/A4/A5 pass used douconca's default `divideBySiteTotals = TRUE` (equal year weights), not the pre-stated
  spend-weighted setting. Caught by the fourth-corner parity check; all four re-run with `divideBySiteTotals = FALSE`
  (primary, reported). The equal-weight run is kept in out/<book>/eqsite/ as a sensitivity; conclusions unchanged.
- A4: trait *regression* weights are aliased (function is nested in segment), so stability uses the inter-set
  correlations of traits with axis 1 instead.
- A5: environment for prediction is linear year only (rank 1), because an orthogonal quadratic basis cannot be
  extrapolated to a held-out year without refitting.
