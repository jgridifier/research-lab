# Pre-registration — Methods scout 2026-12-08: Budyko–Fu supply/demand curve on Q3 (written before any Q3 fit)

Written 2026-12-08 at 2:24 PM ET (file timestamp), before any model was fitted to the Q3 panel (first results 2:25 PM ET). Pushed to GitHub after the run, not before; sensitivities S1–S3 and the retention gap in the results are post-hoc and labelled so. Descriptive only; this is not the
pre-registered Y-9C forecast study and does not run it.

**Mapping (hydrology → Q3).** Supply P = net income in the payout calendar year (BHCK4340, > 0 only).
Actual "evaporation" E = gross payout = common dividends BHCK4460 + treasury-stock purchases BHCK4783.
Demand PET = stressed headroom H = max(SA minimum CET1 ratio − 4.5, 0)/100 × RWA (the capital the firm could pay
out and still clear the 4.5% post-stress minimum). Aridity φ = H / P; evaporative index y = E / P.
Fu (1981): y = 1 + φ − (1 + φ^ω)^(1/ω), ω > 1. Payout year = exercise year Y (results mid-Y, payouts calendar Y);
next-year timing uses Y+1 from the Y-9C file.

**Filters (fixed now).** NI > 0, RWA and SA min CET1 present, y ≤ 3, φ ≤ 20. Exercise years 2013–2025.
December 2020 resubmission rows not used (the panel has one 2020 row per firm).

**Analyses and what counts as promising.**
- A1 (Q3.1/Q3.2, regimes): pooled Fu fit (least squares on y). Pre-stated: promising if the cross-sectional slope of y
  on φ is at least 3× steeper for φ < 1 than for φ > 1 (firm-cluster bootstrap 90% CI of the ratio excludes 1),
  i.e. payouts respond to headroom only where headroom binds. The linear OLS answer (one slope) is reported alongside.
- A2 (Q3.3, attribution): Wang & Hejazi (2011) decomposition of the change in firm-mean y between 2014–2019 and
  2021–2025 into a curve ("climate": movement in φ) part and an off-curve ("behaviour") part, vs the OLS era-dummy split.
  Pre-stated: report shares; "different answer" if the two methods disagree on which part is larger.
- A3 (benchmark, walk-forward by test year 2016–2025, parameters fit on earlier years only, target same-year y,
  contemporaneous φ; descriptive out-of-sample fit, not a forecast): climatology, OLS(φ, drawdown z, pre-tax z),
  ARDL(1,0) (lag y from Y-9C + same X), SARIMAX(1,0,0)+exog per firm with ≥ 7 tested years else ARDL,
  Fu pooled (1 parameter), Fu-ARDL (OLS of y on Fu(φ; ω̂) and lag y). Promising: Fu pooled RMSE ≤ OLS RMSE;
  strongly promising: Fu-ARDL beats ARDL and SARIMAX with a year-block bootstrap 90% CI of the MSE difference below 0.
- A4 (nulls, 999 draws each): within-year permutation of φ across firms, and a persistence-matched circular shift of
  each firm's φ series over its own tested years. Statistic: R² of the pooled Fu fit. Promising: p ≤ 0.05 on both.
- A5 (stability): pooled ω by exercise year (firm bootstrap 90% CI), leave-one-year-out. Pre-stated test: the 2020
  and 2021 payout restrictions (buybacks suspended 2020Q3–2021Q2) act like a "direct human impact": ω̂_2020 is below
  every year 2014–2019. ω̂ range over 2014–2019 reported as the stability measure.
- A6 (timing): R² of the pooled Fu fit for same-year y_Y on φ_Y vs next-year y_{Y+1} on φ_Y.
- Parity: Python Fu fit vs budykoR 1.1.0 (`budyko_fit`, Fu, nls and mae) on budykoR's `testdata` and on our pooled
  firm-years (budykoR drops points with y > φ; noted). Bar: |Δω| ≤ 0.01.
