# Pre-registration — methods scout 2026-12-07: generalized dissimilarity modelling (GDM) on Q1.4

Written 2026-12-07 ~2:25 PM ET, before any GDM fit on our data. Runs happen once; results stand. Seed 20261207.

## Data (real public aggregates only)
Monthly, 2018-05 .. 2025-12 (n = 92 months = "sites"; 4,186 month pairs).
- Composition ("species"): OFR repo volumes in 9 venue x tenor segments (DVP/GCF outstanding, tri-party TRIV1 transaction volume; ON, <=30d, >30d),
  monthly means, lab file runs/2026-11-15/kairos/mix_monthly.csv (built from /workspace/research/drive_inv/data/cleared_repo_daily.csv.gz,
  last vintage wins; known OFR bucket change 2025-08-14 for <=30d). Converted to shares; dissimilarity = Bray-Curtis on shares.
- Predictors (month-level), from /workspace/ms-1114/q1/monthly.csv: pb = log Form PF prime-broker borrowing (tab 8.27, Secured_Prime Broker),
  rr = log Form PF reverse-repo borrowing (Secured_Reverse Repo), fails = log NY Fed primary-dealer financing fails (PDFTD-USTET, monthly mean),
  rate = OFR DVP overnight average rate (%). Time enters as GDM's "geographic" term: x = month index, y = 0, so geographic distance = |months apart|.
- Form PF values are used at their reference month, not their publication date (descriptive question, no trading use).

## Analyses and pre-stated criteria
A1 (Q1.4 direct). GDM (gdm 1.6.0-7, geo = TRUE, 3 I-splines per predictor, default knots). Report deviance explained, intercept, I-spline coefficient sums.
 Importance of a predictor = full-model deviance explained minus that of the model refitted without it (percentage points).
 Nulls for pb and rr: (i) the package-style site permutation (permute the predictor's values across months, refit; same logic as gdm.varImp), B = 199;
 (ii) a circular-shift null that keeps autocorrelation (shift the predictor series by k ~ U{12..n-12} months against everything else), B = 199.
 "Form PF borrowing moves the mix" is PROMISING if pb (or rr) importance >= 2.0 points AND circular-shift p <= 0.05.
 Expected beforehand: time and rate dominate; PF borrowings add little once time is in.
A1b (shape: the result a linear tool cannot give). From the fitted rate I-spline: report where along the rate axis turnover accumulates.
 Called a THRESHOLD if >= 60% of the rate spline's total rise happens within a rate interval covering <= 30% of the observed rate range (scanned over all intervals on a 0.01% grid).
A2 (stability). Same model on 2018-05..2021-12 and 2022-01..2025-12; and rolling 36-month windows stepped 6 months.
 Report deviance explained and coefficient sums per window. STABLE if the top predictor by coefficient sum (excluding time) is the same in both halves.
A3 (vs standard tools).
 (a) Partial Mantel (vegan, Pearson, 999 site permutations) of BC on |d pb| given |d t|; and linear matrix regression (MRM-style OLS on pair distances).
     Compare their site-permutation p with the circular-shift p for the same statistic.
 (b) Time-indexed walk-forward: target y_t = BC(t, t-12) (12-month mix turnover). Predictors |12-month change| in pb, rr, fails, rate (contemporaneous;
     a conditional, not real-time, exercise because Form PF publishes with a lag). Expanding window, test 2022-01..2025-12 (48 months), refit monthly.
     Models: naive y_{t-1}; OLS on the four |changes|; ARDL(1,1) (y_{t-1}, x_t, x_{t-1}); SARIMAX(1,0,0) with the four exog; GDM fitted on training months
     only, predicting the pair (t, t-12). PROMISING if GDM RMSE <= 0.90 x the best of OLS/ARDL/SARIMAX. Expected beforehand: a miss (ARDL persistence).
A4 (null calibration, size). 200 synthetic pb series: random walks with Gaussian steps scaled to pb's observed monthly-change sd (no link to the mix by construction).
 For each, the site-permutation p and the circular-shift p for pb importance (B = 99 each). Report rejection rates at 0.05.
 The site permutation is CALLED ANTI-CONSERVATIVE if its rejection rate > 0.10; the shift null is CALIBRATED if in [0.02, 0.08].
A5 (home-field reproduction). gdm README southwest example: gdm(gdmTab, geo = TRUE). Targets: deviance explained 80.208%, intercept 0.277, bio19 coefficient sum 1.809.
A6 (timing). Median of 3 fit times at n = 92 (ours), and synthetic n = 500 and 1,000 sites with 5 predictors.
