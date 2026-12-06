# Pre-registration — methods scout 2026-12-06: DD-SIMCA (data-driven SIMCA one-class models) on Q2.2

Written 2026-12-06 ~2:27 PM ET, before any DD-SIMCA run on the Q2 mocks. Runs happen once; results stand.

Data: SYNTHETIC mock ZBB books only (/workspace/q2-mock-zbb/output/{Corning_mock,MorganStanley_mock}; generator seed 20261113).
The answer key (ground_truth.json) is used only for scoring, never as a feature.

Units: programs with >= 4 years of actuals. Features (numbers only, no text, no labels):
contractor share, log $ per FTE, volatility of log actual growth, last-3-year log slope, sd of log(actual/budget), mean log actual.

One-class models (ddsimca 1.1.0, PCA, centre + scale, classic limits, alpha = 0.05, gamma = 0.01), one per stated label:
C1 stated cost type = people (target planted type: stated_people_actually_vendor);
C2 stated discretionary = mandatory (target: stated_mandatory_actually_discretionary);
C3 stated intent = grow (target: stated_growth_actually_declining).
Negative control: stated_transform_actually_run and stated_run_actually_transform (no numeric channel in the generator).
Number of components A in 1..4 chosen "rigorously" (Rodionova et al. 2016): training sensitivity closest to 0.95, members only, no answer key.
"Flag" = rejected (extreme or outlier) at alpha = 0.05.

A1 (direct, Q2.2). Promising if all hold:
 P1 calibration: false-flag rate on clean members (no planted mismatch, no drift) in [2.5%, 7.5%] in >= 4 of 6 class x mock cells,
    and closer to 5% than a within-class Mahalanobis chi-square(6) test at 0.95 in >= 4 of 6.
 P2 detection: recall on the targeted type >= 3x the clean false-flag rate in >= 4 of 6 cells; recall >= cross-fitted logistic
    regression (stated class vs rest, 5-fold, flag the same number of lowest p(stated class)) in >= 4 of 6.
 P3 negative control: transform<->run planted programs flagged at <= 2x the clean rate (pooled over cells).
 Null: random member subsets of the positives' size (9,999 draws), one-sided p for recall.
A2 (windows / quiet drift). Rolling 3-year windows; a program "drifts" if accepted in its first window and rejected in its last.
 Expected (pre-stated) to MISS: the generator gives category drift no numeric channel. Report recall vs clean rate and Jaccard of flags across windows.
A3 (walk-forward, time-indexed). Features and C1-C3 flags from FY <= 2023 only. Forecast FY2024 (fit through 2023) and FY2025 (refit through 2024),
 log actual, with no-change, pooled OLS (a_t on a_{t-1}, b_t), pooled ARDL(1,1) (a_t on a_{t-1}, b_t, b_{t-1}) and per-program SARIMAX(1,0,0)+budget (counting failures).
 Promising if flagged programs' median |log error| (ARDL) >= 1.5x unflagged in both mocks AND the flag beats a same-size top-volatility screen.
A4 home-field reproduction: ddsimca demo (Oregano Target_Train.csv): Nh/Nq table and training sensitivity per component vs the rendered demo.pdf.
A5 parity/timing: independent NumPy re-implementation of h, q, F and limits vs ddsimca to <= 1e-9; time all fits.
