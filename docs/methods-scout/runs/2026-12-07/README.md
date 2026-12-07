# GDM on Q1.4 (2026-12-07)

Real public aggregates only. Monthly 2018-05..2025-12 (92 months, 4,186 month pairs).
- Composition: OFR repo volumes in 9 venue x tenor segments (`runs/2026-11-15/kairos/mix_monthly.csv`, built from the lab copy of the OFR repo release; last vintage wins; OFR's <=30d bucket change on 2025-08-14 noted there). Shares, Bray-Curtis.
- Predictors: SEC Form PF tab 8.27 monthly prime-broker and reverse-repo borrowing (log $bn), NY Fed primary-dealer financing fails PDFTD-USTET (log, monthly mean), OFR DVP overnight average rate; from the 11-14 Q1 panel (`/workspace/ms-1114/q1/monthly.csv` on the box). Time = GDM's geographic term (month index).
- `PREREG.md`: written 2026-12-07 about 2:25 PM ET and pushed (commit 4342715) before any run. `found_via.md`: discovery log.
- `py/prep.py` panel; `py/gdm_q1.R` A1, A1b, A2, A3a, A3b (GDM part), A4, A5; `py/a3b.py` walk-forward naive / OLS / ARDL(1,1) / SARIMAX(1,0,0)+X; `py/a6.R` timing; `py/figs.py` figures. `out/` has every number on the card (computed).
- Environment: R 4.5.3, gdm 1.6.0-7 (CRAN, GPL>=3), vegan 2.7.5; Python 3.13 with statsmodels.
- Deviations: (1) a smoke test of the pipeline fitted the pre-registered A1 model once before the full script (same specification; it printed the deviance explained); (2) the first full run stopped when gdm returned NULL in a walk-forward window; the script was changed to record failed fits as missing and re-run with the same seeds; (3) the first A6 timing measured a lazily evaluated expression (0 s) and was redone in `a6.R`; (4) the A3b scoring rule for failed GDM fits was not pre-stated: the primary comparison uses the 39 months where GDM fitted, the secondary fills failures with the training mean.
