# PREREG — CoDa (Aitchison compositional analysis) on Q3 payouts. Written 2026-11-30 ~2:50 PM ET before any result on our data.
Data: lab verified panel q3_pim_panel.csv (copy of runs/2026-11-17/statis/, sha256 6aa2f52a…), 13 exercises 2013–2025, 360 firm-years with payouts (342 with NI>0). Public data, descriptive only; no Y-9C trading-forecast study is touched.
Composition per firm-year (NI>0): D common dividends (BHCK4460), B gross buybacks (BHCK4783), R retained = NI−D−B. Parts must be >0 for log-ratios; B=0 (128 of 342), D=0 (42), R<=0 (53) are reported, not hidden.
Primary coordinates (amalgamation is legal for essential zeros): b1 = ln((D+B)/R) [how much], b2 = ln(D/B) [which channel; only D,B>0]. Zero pattern modeled separately (logit of B>0, D>0).
Covariates: SA CET1 drawdown, SA pre-tax income rate, SA loan-loss rate (z-scored within year), year fixed effects; firm-clustered SEs. Window split 2013-19 vs 2020-25.
A1 (Q3.1/Q3.5 direct): does the stress path shift b1 and/or b2? PROMISING if (i) at least one stress covariate has a firm-clustered |t|>2 on b2 or b1 that also passes a within-year shuffle null (p<0.05, 4,999), AND (ii) same sign in both windows, AND (iii) the standard payout/NI OLS does not show the b2 channel (shows only a pooled effect).
A2 (closure): raw-share correlation of (D/NI, B/NI) vs the same under a parts-independent null (shuffle each part within year, reclose) and vs log-ratio variation. PROMISING if the raw correlation is in the null's 95% band (i.e. closure alone explains it) while the log-ratio statistic is outside it, or the reverse.
A3 (walk-forward 2016–2024, fit on earlier years only): predict next-year payout/NI (firms NI>0 both years) and next-year dividend share by OLS, ARDL(1,0), SARIMAX(1,0,0)+exog per firm (>=7 obs else ARDL fallback, as in 2026-11-23 bench), vs CoDa-balance models (same lags/covariates, balances back-transformed). PROMISING (as a forecaster) if CoDa RMSE <= 0.98x best standard on payout/NI; otherwise report as structure tool only, no forecasting claim.
A4: leave-one-year-out stability of the A1 signs; era permutation.
Home repro: ArcticLake (compositions) ilr parity vs NumPy port (<1e-10) and depth regression; closure simulation (Pearson 1897 effect).

## Addendum (deviations, written after the runs)
- A2 null first used shuffled amounts (size leaks in, null too weak); re-run on shuffled shares of net income; only the share version is reported. Strict reading of the A2 bar (one statistic in band, other out) is not matched: both are outside their bands.
- A1: b1 uses ln((D+B)/R) (scale-free), not the ilr1 scaling; same sign and significance structure. The SCB subsample, zero-pattern logits and trim check were added after seeing the first outputs (exploratory).
- A1 bar: not met (b2 drawdown cluster t −1.77; plain dividend-share OLS on the same rows t −2.05).
- A3: dividend-share target added; hurdle = logit(dividend-only) + OLS on logit-share (interior), bb-only class (2 rows) folded into interior. Bar (<= 0.98 x best standard) met narrowly. SARIMAX for payout/NI added after first run.
- Run order: scripts in py/ (run from a folder holding q3_pim_panel.csv = runs/2026-11-17/statis/q3_pim_panel.csv, sha256 6aa2f52a…). Seeds: a1 1130, a2 7, a3 bootstrap 3.
