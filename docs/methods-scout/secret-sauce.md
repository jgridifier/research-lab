# Secret sauce plans

*Edition 1 · 2026-11-12 · America/New_York (EST), four already-scouted methods. Edition 2 · same day, ad hoc exotic scout: codyn and Lovell proportionality, grounded in [2026-11-12-adhoc](2026-11-12-adhoc.html). Edition 3 · scheduled 2026-11-12 scout (catch-up published 2026-11-13): ecotraj and lphom, grounded in [2026-11-12](2026-11-12.html). Edition 4 · scheduled 2026-11-13 scout: ebnm and DenseLines, aimed at Q2, grounded in [2026-11-13](2026-11-13.html) (SYNTHETIC mock data). Edition 5 · scheduled 2026-11-14 scout (interrupted, completed 2026-11-15): CRQA and IDR, aimed at Q1 and Q3, grounded in [2026-11-14](2026-11-14.html) (public data). Later editions append the 11-15, 11-16 and 11-17 scouts; edition 8 · 2026-11-17: event coincidence analysis (Q1) and STATIS (Q3), grounded in [2026-11-17](2026-11-17.html) (public data); edition 9 · 2026-11-18: STEM (Q2, SYNTHETIC mocks) and the storm hysteresis index (Q1, public data), grounded in [2026-11-18](2026-11-18.html); edition 10 · 2026-11-19: partial-order ranking (Q3, public data) and phylogenetic signal (Q2, SYNTHETIC mocks), grounded in [2026-11-19](2026-11-19.html). Edition 18 · 2026-11-30: compositional data analysis (Q3, public data), grounded in [2026-11-30](2026-11-30.html). Plans only.*

This is a running file. Each daily methods scout should append plans for that day's methods in the same form. Edition 1 covers the four methods already scouted: changeforest and partykit ([2026-11-10](2026-11-10.html); [RESULTS](https://github.com/jgridifier/analysis-skills/blob/main/methods/changeforest/RESULTS.md) and [RESULTS](https://github.com/jgridifier/analysis-skills/blob/main/methods/partykit/RESULTS.md)) and MARSS and InspectChangepoint ([2026-11-11](2026-11-11.html), aimed at [Q1](QUESTIONS.md)). No new fits were run. Every number below is from those pages, their run JSON, or the RESULTS files. Nothing is being built, nothing is promoted, and no `APPROVAL.md` is written.

**Jared's ask (2026-11-11):** a plan for secret sauce that could make each package truly extraordinary, ranging from engineering (for example a faithful Python or Rust port of an R-only package, validated against the original as oracle for parity, then speed) to a full theoretical math modification.

**Format.** Each method has exactly three avenues, always in this order:

1. **Engineering** — port, speed, or scale (for example a Python or Rust port against an R oracle).
2. **Math** — a theoretical modification: a new estimator, null, or inference procedure.
3. **New use on our data** — a novel application or extension tied to a research question.

For each avenue: what it is in plain math, why it matters on our data (tied to a weakness we actually saw), the closest prior work with a real citation (or a clear statement that none was found), effort (S / M / L), and how we would test that it beats the original (a pre-registered metric plus a null). One avenue per method is the **top pick**. Effort: **S** is days, **M** is one to a few weeks, **L** is a substantial port or a paper-scale theoretical change.

**Forecasting is lower priority.** Jared's own model framework is at v2.1, and it moved past MARSS-style state-space models at v0.1. MARSS is treated here as a v0.1-era tool for *decomposing* sticky versus market-driven share and *visualizing* that split, not as a forecasting upgrade. Its three avenues stay off forecasting improvements. The other methods are also pointed at description, inference, and visualization rather than at beating a forecast baseline.

**Found via.** Each method has a "Found via" line: the channel, the exact link, and the date, taken only from the 11-10 and 11-11 scout pages, their run folders, and the watchlist. If a paper URL was not recorded, that is stated.

## Top picks

| Method | Top pick | One line |
|---|---|---|
| changeforest | **Math** | A block-permutation test of the classifier gain, so weekly breaks have to beat a dependence-aware null, not just an iid shuffle. |
| partykit | **Math** | Conditional-inference and MOB split tests that stay valid under serial dependence and persistent state variables. |
| MARSS | **Math** | A finite-sample test of "sticky vs slow mean reversion" that can label a single firm at 40 quarters, for the decomposition, not for a forecast. |
| InspectChangepoint | **Math** | A sparse-projection "who moved" procedure whose size is right under persistent (near-unit-root) share levels, or under a change in drift. |
| codyn | **Math** | A compositionally valid variance ratio in ilr (or clr) coordinates — official VR on shares is identically 0 — and a rank-shift null that does not wrap trending series. |
| Lovell proportionality (ρ) | **Math** | A formal partial-ρ given market factors, with a persistence-aware null whose size is demonstrated at 40 and 62 quarters. |
| ecotraj | **Math** | An increment-level market/residual trajectory split with a sign-flip test whose size is right — level residualization hid the sticky walk. |
| lphom | **New use** | Form ADV Schedule D filers as the voting units, so the transfer matrix can actually be identified. |
| ebnm | **New use** | "Is this move real?" lfsr flags for every program in a budget cycle: 6–7× BH's calls at ≤ 1.5% wrong sign on the Q2 mocks. |
| DenseLines | **Engineering** | A gap-safe, weighted Rust core with a Python binding. The reference returns NaN on start/stop programs, and the exact NumPy port is 10–120× slower. |
| CRQA (crqa) | **Math** | An order-aware cross-recurrence test: alignment-dependent statistics, max-T over lags and windows, persistence-matched surrogates — full-plot RR on categorical states is shift-invariant. |
| IDR (isodistrreg) | **Math** | A monotone stress index (distributional single index) so several stress covariates can be combined without the weak 2-D partial order that lost to OLS. |
| ecofolio (mean-variance PE) | **Math** | A noise-corrected Taylor's law: budget–actual disagreement estimates observation noise, which inflated the average-CV portfolio effect from 1.54 to 3.36 on the Corning mock. |
| pim (probabilistic index models) | **New use** | Text versus numbers as a within-subsegment probabilistic index (Q2.2), against the 11-13 benchmark AUC of 0.78. |
| Event coincidence analysis (ECA) | **New use** | Conditional ECA: does "fails spike one week after an unwind" survive with VIX and DVP-spread spike weeks held out? |
| STATIS multi-table analysis | **Math** | A reliability-corrected RV so single odd years can be tested, unbiased within ±0.01 in simulation at our design. |
| STEM short time-series clustering | **New use** | Text enrichment per real shape (STEM's GO-enrichment analogue) on the Q2 mocks: which description terms sit in which real shape. |
| Storm hysteresis index | **Math** | A calendar-locked null (shift by whole quarters) to test whether the anticlockwise spread loop survives quarter-end timing. |
| Partial-order ranking (netrankr) | **Math** | Noise-aware dominance: order firms only when worse beyond projection noise on every indicator, then recompute rank probabilities and the payout tests. |
| Phylogenetic signal (phylosignal) | **Math** | Measurement-error-corrected λ using each program's slope standard error, to split shared growth from noise (observed λ 0.52 vs 1.22 noise-free). |

---

## changeforest

Londschien, Bühlmann & Kovács (2023), "Random Forests for Change Point Detection", *JMLR* 24(216):1–45. Rust core with Python and R bindings, v1.2.1. Scouted on [11-10](2026-11-10.html); three applications reproduced in analysis-skills, [RESULTS](https://github.com/jgridifier/analysis-skills/blob/main/methods/changeforest/RESULTS.md). Novelty: niche. Status: recommended, awaiting approval — not promoted.

**Found via.** PyPI and crates.io, seen 2026-11-10. Recorded links: [https://pypi.org/project/changeforest/](https://pypi.org/project/changeforest/), [https://crates.io/crates/changeforest](https://crates.io/crates/changeforest), and [https://github.com/mlondschien/changeforest](https://github.com/mlondschien/changeforest) (the watchlist's link). The 11-10 footer also records scanning the JMLR (2023) paper; an exact paper URL was not recorded. An X search that day is recorded as turning up only noise (the collision was with the name "partykit").

**What our runs showed.** The method finds volatility and correlation breaks that a mean-change test misses (0 mean breaks vs 35 distributional breaks on weekly changes; 28 daily breaks, including the 2022 stock–rate correlation flip). It scales well (9,174 × 4 daily rows in 1.2 s; 16,000 synthetic rows in 0.70 s) and returns 0 breaks on iid-shuffled data. The weakness is the independence assumption. On weekly *levels* it produced 63 breaks spaced about 27 weeks apart (an artifact). On weekly *changes*, a stationary VAR(1) null fitted to the data (spectral radius 0.957, no breaks by construction) still produced 20–37 breaks in 5 simulations — as many as the real data (35; 32–47 across seeds). A VAR(1) prewhitening remedy, already tested in RESULTS, left 22 breaks, 12 of which recurred in at least 8 of 10 seeds (including 2007-07, 2008-10, 2019-12, 2020-06, 2022-01), and 0–2 breaks on the same VAR null applied to residuals. Daily changes already pass that null (radius 0.50, 0 breaks in 3 simulations). Break counts are seed-sensitive; the skill lesson is to report only the multi-seed core. The package already has a Rust core, so the engineering avenue is not a port.

### Three avenues

| # | Avenue | Pitch | Effort | Headline test | Pick |
|---|---|---|---|---|---|
| 1 | Engineering | Bake persistence check, VAR(1) prewhitening, 10-seed consensus, and the VAR null into the crate as a first-class time-series mode. | M | Parity with the hand-rolled RESULTS (12 stable prewhitened breaks; 0–2 on the VAR null), then speed of that whole pipeline. | |
| 2 | Math | Replace the iid permutation test of the classifier gain with a block-permutation (dependence-aware) test, so a break has to beat residual autocorrelation, not just a shuffle. | L | On VAR(1) surrogates with radius 0.957 and no breaks, the false-break rate is near a pre-registered α (original: 20–37 breaks, as many as the real weekly series). | **Top** |
| 3 | New use on our data | Use the stable market-regime dates (including the 2022 correlation flip) to ask whether Q1 sticky-share increments cluster at those dates. | S | Mean absolute MARSS sticky increment in a window around those dates, versus a circular-shift null of the sticky series. | |

### 1 · Engineering: a first-class time-series mode in the crate

**What it is.** The original procedure, for a segment \((u,v]\) and a candidate split \(s\), fits a classifier labelling rows as left or right of \(s\) and keeps the split if a permutation test of the classifier log-likelihood-ratio gain \(G(s)\) rejects. The engineering sauce does not change \(G\). It makes mandatory, inside the crate, the pipeline we already had to hand-roll: (i) refuse to run on persistent levels; (ii) estimate a VAR(1) and, if the spectral radius is high, prewhiten; (iii) run 10 seeds and return only breaks that recur in at least 8 of 10; (iv) always report a stationary VAR(1) null (because the iid shuffle passed on weekly changes even where the VAR null failed). Meinshausen & Bühlmann (2010), *JRSS-B* 72(4):417–473, is the closest formal frame for the multi-seed core (stability selection); applying it to changeforest breaks is engineering, not new theory.

**Why it matters on our data.** Weekly changes failed the VAR null until we prewhitened by hand. Daily changes did not need it. A default that checks persistence and reports the consensus set would have stopped us from reading the raw 35 weekly breaks as a result. Seed sensitivity (32–47) was the reason the 11-10 verdict was "interesting" rather than adopt.

**Closest prior work.** Londschien, Bühlmann & Kovács (2023) already implement the forest, the gain, and an (iid) permutation step, in Rust. We did not find a first-class time-series mode that bundles prewhitening, multi-seed consensus, and a VAR null. Meinshausen & Bühlmann (2010) is the closest work on selection frequencies.

**Effort.** M.

**How we would test it.** Pre-registered parity, then speed. On the same weekly and daily panels (no new data), the pipeline must recover the RESULTS numbers: 12 prewhitened weekly breaks that recur in at least 8 of 10 seeds, 0–2 breaks on the VAR(1) residual null, and the same 28 daily default-seed dates with 0 VAR-null breaks. Timings are compared only after parity, on a stated machine, for "10 seeds + VAR null" versus the same steps in Python around the existing crate. The null is the same fitted VAR(1) (radius 0.957 weekly, 0.50 daily). This beats the original *package* by making the passing analysis the default, not by changing the estimator.

### 2 · Math: a block-permutation test of the gain (top pick)

**What it is.** The original permutation shuffles rows, which is valid only if rows are exchangeable. On weekly changes they are not (VAR radius 0.957). Prewhitening fixes the size empirically, but it changes the series: it looks for breaks in innovations, and can miss or move a break that is a change in the autoregressive structure itself. The math sauce keeps \(G(s)\) on the original (differenced) series and changes the *test*: split the series into blocks of length \(L\) long enough to cover the short-run dependence, permute whole blocks, and keep a split only if \(G(s)\) exceeds the \((1-\alpha)\) quantile of the block-permuted gains. That is Kirch's (2007) block-permutation idea, applied to the classifier gain rather than to a CUSUM. We would still not run on undifferenced near-unit-root levels (radius 0.997); block permutation is a short-range device, not a unit-root device.

**Why it matters on our data.** This is the headline weekly failure: 20–37 breaks on a no-break VAR(1) null, against 35 on the real data. The iid shuffle gave 0, and was the wrong null. A valid test on the original weekly changes would let us date volatility and correlation regimes without first stripping a VAR, and without taking 20–37 false breaks as the price.

**Closest prior work.** Kirch (2007), "Block permutation principles for the change analysis of dependent data", *Journal of Statistical Planning and Inference* 137:2453–2474, proves that block permutation yields the right critical values for CUSUM-type change-point statistics under linear-process dependence. Zeileis & Hothorn (2013), "A toolbox of permutation tests for structural change", *Statistical Papers* 54(4):931–954, discuss block permutations for structural-change tests and point to Kirch. We did not find a paper that applies block permutation to Londschien, Bühlmann & Kovács's classifier gain. Their 2023 theory is for (consistent) classifiers under the paper's assumptions, with a permutation step that, as they note, is not a fully exact permutation test.

**Effort.** L (the empirical wrapper is closer to M; a consistency proof for the block-permuted gain is L).

**How we would test it.** Pre-registered size and power, on the panels we already have, plus the same VAR(1) generator used in RESULTS. **Null (size):** 200 simulated weekly series from the fitted VAR(1) (radius 0.957, no breaks). The original method's break counts were 20–37 in 5 draws. The new test passes if the fraction of series with at least one break is at most a pre-registered \(\alpha\) (for example 0.10, Bonferroni-aware if we also look at daily). **Power:** on the real weekly changes, the test should still recover a pre-registered fraction (for example at least 8 of 12) of the stable prewhitened dates that RESULTS already trusts (2007-07, 2008-10, 2019-12, 2020-06, 2022-01, and the rest of that 12), at a stated tolerance (the 11-10 weekly tolerance was ±13 weeks). **Sanity:** on daily changes, where the original already has 0 VAR-null breaks, the new test must not invent a crop of breaks, and must keep a pre-registered fraction of the 23 daily breaks that recurred in at least 8 of 10 seeds.

### 3 · New use on our data: regime-timed sticky-share attribution, for Q1

**What it is.** changeforest says *when* a market distribution changed, not *what* share did. The 11-10 page already suggested pairing it with a MOB tree or with per-segment summaries. The new use, aimed at [Q1](QUESTIONS.md), is: take the stable daily and weekly market-regime dates (including the 2022 VIX–rate correlation flip, which both frequencies recovered) and test whether MARSS sticky-state increments from the 11-11 PROXY dealer-share panels cluster at those dates more than under a circular shift of the sticky series. In plain terms: if \(S_t\) is a dealer's smoothed sticky increment and \(\mathcal{B}\) is the set of market-break dates, compare \(\frac{1}{|\mathcal{B}|}\sum_{b\in\mathcal{B}} |S|\) in a small window around each \(b\) to the same statistic after circularly shifting \(S\). This uses only fitted structure already published (break dates and sticky-state paths). It is descriptive. The 11-11 panel overlaps a pre-registered Y-9C forecast window; this application would run none of that track's forecasts.

**Why it matters on our data.** Q1 asks whether share moves are market-driven or sticky. MARSS decomposed the PROXY shares; Inspect found no share *break* that cleared a persistence null (gradual drift, not shocks). The open question is whether the gradual sticky moves (foreign-IHC retreat; GS→JPM on equity revenue) line up with market-regime changes that changeforest *does* date cleanly, especially at daily frequency where the VAR null already passes. If they do not, that is evidence the sticky migration is not just "the market regime changed."

**Closest prior work.** We did not find a paper that uses classifier-based distributional regimes as event times for a compositional share decomposition. The two ingredients are the 2023 changeforest paper and the 11-11 MARSS decomposition (Holmes, Ward & Wills 2012, as used there). Circular-shift nulls for the sticky-increment correlations were already used on 11-11.

**Effort.** S (no new estimator; a short script on published aggregates and already-fitted states).

**How we would test it.** Pre-registered metric: for GS and JPM equity-revenue sticky increments (and, separately, for the foreign-IHC trading-asset group), the mean absolute increment in a ±1-quarter window around market-regime dates, versus 1,000 circular shifts of the sticky series (the same null family as 11-11). The result "beats a null of no alignment" if the real statistic is beyond a pre-registered tail (for example, one-sided \(p < 0.05\), BH-adjusted across the pre-registered pairs). A negative result is also a result, and would be reported as such. No forecast metric.

**Why Math is the top pick.** The package is already fast and already in Rust. The thing that changed what we believed on our weekly data was a failed dependence null. Making that null the *test*, not a post-hoc patch, is the extraordinary step.

---

## partykit (ctree and MOB)

Hothorn, Hornik & Zeileis (2006), "Unbiased Recursive Partitioning: A Conditional Inference Framework", *JCGS* 15(3):651–674; Zeileis, Hothorn & Hornik (2008), "Model-Based Recursive Partitioning", *JCGS* 17(2):492–514; Hothorn & Zeileis (2015), "partykit: A Modular Toolkit for Recursive Partytioning in R", *JMLR* 16:3905–3909. R package partykit 1.2-29, C core via libcoin. Scouted on [11-10](2026-11-10.html); three applications reproduced in analysis-skills, [RESULTS](https://github.com/jgridifier/analysis-skills/blob/main/methods/partykit/RESULTS.md). Novelty: well-known (less of a scout "diamond"). Status: recommended with a scoped skill, awaiting approval — not promoted. R-only.

**Found via.** CRAN, [https://cran.r-project.org/package=partykit](https://cran.r-project.org/package=partykit), seen 2026-11-10. The 11-10 footer records scanning "CRAN (partykit and Zeileis-group packages)" and the JCGS (2006, 2008) and JMLR (2015) papers; exact paper URLs were not recorded. An X search the same day "turned up only noise… because 'partykit' collides with an unrelated web framework."

**What our runs showed.** The trees are readable and fast (full-sample ctree in 25 ms; 300 block-bootstrap refits in 3.6 s; ctree 0.07 s on a 30,740-row replicated county table, lmtree 13.5 s). MOB is the best 11-10 result: one NFCI split at 0.057, the VIX→credit-spread slope roughly doubles (0.0293 → 0.0587), calendar time does not split (\(p = 0.83\)), and BIC improves from −350.5 (pooled) to −513.6. As a *forecaster* of 6-month spread changes, ctree lost to the historical mean (OOS \(R^2 = -0.31\)); we are not proposing to fix that, and forecasting is lower priority. The weakness that matters is inference on time series. ctree's permutation tests assume exchangeable rows. A circularly shifted response (keeps autocorrelation) still produced a tree split in 60% of 100 shifts. For MOB, circularly shifting the partitioning variables still produced a split in 53% of 100 shifts: the instability test is picking up volatility clustering that any persistent state variable can flag. The county cross-section is fine (iid-permuted response split in 0% and 4% of 50 permutations; the right null there).

### Three avenues

| # | Avenue | Pitch | Effort | Headline test | Pick |
|---|---|---|---|---|---|
| 1 | Engineering | A faithful Python or Rust port of ctree and MOB, with R partykit 1.2-29 as the oracle for parity, then speed. | L | Split variables, thresholds, leaf counts and MOB coefficients match the three 11-10 applications; then speed versus 3.6 s / 13.5 s in R. | |
| 2 | Math | Dependence-aware split tests: block-permutation linear statistics for ctree, and a fluctuation test for MOB that stays size-correct when the state variable is persistent. | L | Circular-shift false-split rate near a pre-registered α (original: 60% for ctree, 53% for MOB), while the county trees and the real NFCI MOB split still appear. | **Top** |
| 3 | New use on our data | MOB of Q1 dealer share–market loadings, partitioned by financial conditions, to see whether the market part of the share decomposition itself changes with NFCI or VIX. | S | A split that clears a circular-shift null of the partitioning variables, with a better description (for example BIC) than constant loadings. | |

### 1 · Engineering: a faithful Python or Rust port, R as oracle

**What it is.** The same estimators as the R package. For ctree, the linear association statistic \(T_j\) and the Strasser–Weber permutation moments \((\mu_j, \Sigma_j)\) that produce the quadratic form \(c_j\), computed today in C via libcoin; then a cut-point search on the selected variable. For MOB, a parametric model in each node and an M-fluctuation test of parameter instability along each partitioning variable (Zeileis 2005). The port is faithful if, on a frozen oracle (partykit 1.2-29, the 11-10 version), it reproduces splits, thresholds, leaf membership, and node coefficients to a pre-registered tolerance. Speed comes after parity. This is Jared's example of engineering sauce, and it is the right one here: partykit is R-only, and our TRACE-style stack is Rust with thin bindings.

**Why it matters on our data.** We already want 300-bootstrap stability tables as a matter of course (3.6 s in R, cheap enough nightly). A Rust libcoin-equivalent would make that, and MOB on larger panels, native in the same stack as changeforest. It also makes a future dependence-aware test (avenue 2) shippable in one place.

**Closest prior work.** The R package and libcoin are the oracle, not a prior port. A search for a Python or Rust implementation turned up packages that implement *related* permutation-based trees; we did not find a port with a documented parity suite against partykit on real panels. We are not treating any of those as a faithful oracle-tested port. Zeileis (2005) and Hothorn, Hornik & Zeileis (2006) are the math being ported.

**Effort.** L.

**How we would test it.** Pre-registered parity against R partykit 1.2-29 on the three 11-10 applications, using the same panels (byte-identical inputs were already used in analysis-skills). **Metric:** the same comparison used in RESULTS (default absolute tolerance \(10^{-4}\) on coefficients and p-values; exact match on split variable, threshold to the published rounding, leaf \(n\), and rules). Application 3's CV scores are allowed the same documented exception (fold assignment depends on the RNG stream). **Then speed:** 300 block-bootstrap refits of application 1, and lmtree on the 30,740-row replicated county table, on a stated machine, versus the recorded R times (3.6 s and 13.5 s). The port "beats" the original on speed only after parity is exact. The circular-shift null is not this avenue's test.

### 2 · Math: dependence-aware ctree and MOB split tests (top pick)

**What it is.** Two related changes, one per algorithm.

For ctree, replace the exchangeable-row Strasser–Weber permutation moments with a *block* permutation of the influence functions \(h(Y_i)\) (and, if needed, of the pairs \((X_i, Y_i)\)). The linear statistic \(T_j\) is unchanged; its null distribution is taken from block permutations that keep serial dependence inside blocks, in the sense of Kirch (2007) and of the structural-change permutation toolbox in Zeileis & Hothorn (2013). A split is declared only if this dependence-aware p-value clears \(\alpha\).

For MOB, there are two layers, and we should not pretend they are the same. (i) Serially correlated *scores*: partykit can take a sandwich / clustered covariance for the M-fluctuation test (Zeileis 2005; the package suggests `sandwich`). We did not use that on 11-10. The first, small experiment is to rerun application 2 with a HAC covariance and repeat the 100 circular shifts of the partitioning variables. (ii) If that shifted-Z false-split rate stays near 53%, the gap is not just HAC: it is a persistent partitioning variable lining up with volatility clustering. Hansen (2000), "Testing for structural change in conditional models", *Journal of Econometrics* 97(1):93–115, shows that standard break tests have the wrong distribution when regressors (or, here, state variables) are persistent or have their own breaks. The sauce is a split test whose critical values are taken from circular shifts (or a fixed-regressor bootstrap in Hansen's sense) of the partitioning variables, so that "NFCI is persistent and volatility clusters" is in the null, and a split has to beat it.

**Why it matters on our data.** Time-series trees failed the shifted null: 60% (ctree, shifted response) and 53% (MOB, shifted Z). Those are the RESULTS gates that failed, and they are why the recommended skill is scoped to cross-sections, with time-series use only behind a dependence-aware null. Making that null the *split rule*, not a post-hoc veto, is what would make the package extraordinary on panels like ours. The county application should be essentially unchanged (exchangeability is plausible there).

**Closest prior work.** Kirch (2007) and Zeileis & Hothorn (2013) for block-permutation structural-change tests; Zeileis (2005), "A Unified Approach to Structural Change Tests Based on ML Scores, F Statistics, and OLS Residuals", *Econometric Reviews* 24(4):445–466, for the M-fluctuation test MOB already uses; Hansen (2000) for break tests with persistent covariates. We did not find a paper that puts a circular-shift or Hansen-style calibration *inside* partykit's variable-selection step for time-series panels.

**Effort.** L (the HAC rerun is S; a calibrated split rule with theory is L).

**How we would test it.** Pre-registered size and retention of real structure, on the 11-10 panels, no new fits beyond the same circular-shift experiments already defined. **Null (size):** 100 circular shifts of the response (ctree, application 1) and of the partitioning variables (MOB, application 2). The original false-split rates were 60% and 53%. The new tests pass if those rates are at most a pre-registered \(\alpha\) (for example 0.10). **Retention:** on the unshifted data, MOB should still split on NFCI (the published threshold was 0.057; we would pre-register a tolerance, and still require Bonferroni time-split \(p\) not to beat NFCI). ctree's root need not stay "VIX ≈ 32" — that split may itself have been optimism — but the county trees (application 3) must match the original root variables and, up to the documented CV exception, the published leaf counts, under the same iid null that already passed (0% and 4%). **Sanity:** iid-permuted monthly responses, which already split in only 3% for ctree, must not become anti-conservative.

### 3 · New use on our data: MOB of Q1 market loadings

**What it is.** The 11-11 MARSS decomposition assumed constant market loadings \(D\) in \(y_t = x_t + D^\top d_t + v_t\). Window splits already showed that this is not a fixed property of a firm: JPM's equity-revenue share was 88% sticky / 12% market in 2011–17 and 2% sticky / 78% market in 2018–26. The new use is a MOB tree for the PROXY revenue and trading-asset panels: \(\Delta y_t = \beta_0 + \beta^\top d_t + \varepsilon_t\), partitioned by NFCI, VIX, and calendar time, with a circular-shift null of the partitioning variables (the 11-10 lesson, applied from the start). This is a description of *when the market part of the share decomposition changes*, and a visualization of leaf-wise loadings. It is not a forecast.

**Why it matters on our data.** It ties partykit to Q1, and it asks a question MARSS with constant \(D\) cannot. If MOB splits on NFCI and that split *clears* the shifted-Z null, the market-versus-sticky picture should be drawn state by state, not as one variance share for the whole sample. If it does not clear the null, that is also an answer: the window instability in 11-11 1b may be the same persistent-Z artifact we saw on credit spreads.

**Closest prior work.** Zeileis, Hothorn & Hornik (2008) is the MOB method. We did not find an application of MOB to a market-versus-sticky share decomposition, or to these Y-9C PROXY panels. Hansen (2000) is the caution on persistent partitioners.

**Effort.** S–M (an application, plus the mandatory shifted null; smaller if avenue 2 already supplies the test).

**How we would test it.** Pre-registered: (i) whether a split is declared, and on which variable; (ii) the circular-shift false-split rate of the same procedure, which must be at most a pre-registered \(\alpha\) before we read the real split; (iii) a descriptive comparison (BIC, or a full-sample variance split that is allowed to differ by leaf) against the constant-\(D\) MARSS M1 already published. No out-of-sample forecast RMSE, and none of the Y-9C trading-OT forecast trials. PROXY labelling stays on the page.

**Why Math is the top pick.** A port would be valuable (R-only, well-known package), but the thing that failed on our time-series data was the split test. Until that is fixed, a faster port would reproduce the 60% and 53% false-split rates more quickly.

---

## MARSS

Holmes, E. E., Ward, E. J. & Wills, K. (2012), "MARSS: Multivariate Autoregressive State-space Models for Analyzing Time-series Data", *The R Journal* 4(1):11–19. R package MARSS 3.11.10. Scouted on [11-11](2026-11-11.html), aimed at Q1, on a clearly labelled PROXY (FR Y-9C dealer shares, not prime brokerage). Novelty: niche (ecology package, rarely used in this setting). Scout verdict: recommend for the promote workflow — not started, not promoted, awaiting Jared's pick.

**Found via.** CRAN, [https://cran.r-project.org/package=MARSS](https://cran.r-project.org/package=MARSS), seen 2026-11-11 (watchlist "Date seen", and the 11-11 citation). The 11-11 page cites the R Journal (2012) article; an exact journal URL was not recorded. An X search that day is recorded as finding "no method leads and no data." A "sources scanned" list like the 11-10 footer was not recorded for 11-11.

**v0.1-era, not a forecasting upgrade.** Jared's own model framework is at v2.1, and it moved past MARSS-style state-space models at v0.1. The three avenues below treat MARSS as a v0.1-era tool for decomposing sticky versus market-driven share and for visualizing that split. They are deliberately not forecasting improvements (no new nowcast, no walk-forward RMSE target, no claim to beat a random walk). The 11-11 page already reported a mixed one-step comparison and made "no forecasting claim"; we leave that as is.

**What our runs showed.** On the equity-revenue PROXY (E4: JPM, GS, MS, BAC, 62 quarters), market covariates explain 74% (BAC), 62% (MS) and 59% (JPM) of quarterly share-change variance, but only 22% for GS. GS's fall from 52.3% to 23.1% of big-4 equity trading revenue sits almost entirely in the sticky state, and GS's sticky increments mirror JPM's (correlation −0.79, BH \(q = 0.038\)). On trading assets (14 dealers, 40 quarters), net shifts are almost all sticky: foreign-bank IHCs' share fell from 13.8% to 5.9%, with JPM +6.1 points and GS +3.8. The weakness is sample length for *labels*: a matched-persistence null shows that AICc can tell sticky from slow mean reversion at 62 quarters (false "sticky" on stationary AR(1) surrogates 0–18%; power on a true random walk 57–65%) but not reliably at 40 quarters (false "sticky" 15–65%). Decompositions also shift across windows (JPM revenue: 88% sticky in 2011–17, 78% market in 2018–26). Univariate clr fits ignore the sum-to-zero link between dealers. The model is fast enough to use (about 0.2–1 s per univariate fit; the whole 11-11 edition, about 4,000 model selections including nulls and a walk-forward, ran in 11 minutes) and R-only.

### Three avenues

| # | Avenue | Pitch | Effort | Headline test | Pick |
|---|---|---|---|---|---|
| 1 | Engineering | A faithful Python or Rust port of the MARSS Kalman path, with R MARSS 3.11.10 as the oracle, aimed at fast decompositions, persistence nulls, and visualization. | L | Smoothed sticky/market/transient paths, variance splits, AICc choices and net-change attributions match the 11-11 panels; then speed. | |
| 2 | Math | Replace AICc as the sticky-versus-mean-reverting *label* with a finite-sample bootstrap likelihood-ratio test that is calibrated at 40 quarters. | M | At \(T=40\), the false "sticky" rate on stationary AR(1) surrogates drops from 15–65% into the \(T=62\) range (0–18%), with power on true random walks still at least 50%. | **Top** |
| 3 | New use on our data | A joint, compositional model with a structured process covariance, so "who took share from whom" is a parameter, with a visualization of the joint sticky paths. | M | For GS↔JPM, the estimated sticky-increment association has an interval that excludes the clr built-in −0.333, against a circular-shift null; plus a readable joint chart. | |

### 1 · Engineering: a faithful port for decomposition and visualization

**What it is.** The 11-11 model for dealer \(i\) is the centred log-ratio share
\[
x_t = b\, x_{t-1} + w_t,\qquad y_t = x_t + D^\top d_t + v_t,
\]
with AICc comparison of no-sticky, random-walk sticky, no-market, and mean-reverting versions, and a smoothed split of each path into sticky, market and transient parts. The port implements the same Kalman likelihood, the same model set, and the same smoothed states, with R MARSS 3.11.10 as oracle. After parity, speed is used to make the matched-persistence null (40+40 surrogates per dealer) and the charts cheap, including a joint visualization (avenue 3). It is not a forecasting library and would not be tested as one. Closest existing software, not a port: KFAS in R (Helske 2017) was already on the 11-11 watchlist as a faster engine and a cross-check; Python `statsmodels` UnobservedComponents implements Harvey-style structural models. Neither was oracle-tested against MARSS on our panels.

**Why it matters on our data.** The decomposition and the persistence null are the parts we trust and want to reuse on every new share panel (and on real prime-broker data if it arrives). R-only is a friction; 11 minutes for 4,000 selections is acceptable but tight for a more careful short-\(T\) test (avenue 2) or a joint model (avenue 3). A validated port is the engineering path that makes those two avenues practical.

**Closest prior work.** Holmes, Ward & Wills (2012) is the oracle package. Helske (2017), "KFAS: Exponential Family State Space Models in R", *Journal of Statistical Software* 78(10):1–39, is the closest alternative R engine. We did not find a faithful Python or Rust port of MARSS with an oracle parity suite.

**Effort.** L.

**How we would test it.** Pre-registered parity on the published 11-11 aggregates and fitted structure (no raw private rows; the PROXY Y-9C panel is public). **Metric:** AICc for M0/M1/M1n/M2, estimated \(b\) and half-lives, variance splits (sticky / market / transient), net-change attributions, and the published sticky-increment correlations, within a tight tolerance (for example the \(10^{-4}\) style used in analysis-skills, or exact match at the published rounding). **Then speed** of the decomposition-plus-null workload (the matched-persistence simulations of 11-11 1d) on a stated machine, versus the recorded R time. Walk-forward RMSE is not a success criterion.

### 2 · Math: a short-sample test for the sticky label (top pick)

**What it is.** AICc picked "sticky" (M1 or M1n) or "slow mean reversion" (M2) as if that label were reliable. At 40 quarters it is not. The math sauce replaces the AICc decision with a finite-sample test of the hypothesis that matters for the decomposition: is the sticky state a random walk (\(b = 1\), or process variance \(q > 0\) against a stationary alternative) at this \(T\)? Concretely, a parametric bootstrap likelihood-ratio: fit the stationary model (M2, or the matched AR(1) used in 11-11 1d), simulate many series of the same length with the same covariates, recompute the LR against the random-walk sticky model, and label a dealer "sticky" only if the real LR exceeds a pre-registered quantile of that bootstrap. This is the testing idea in Morley, Panovska & Sinclair (2017), who found that a bootstrap LR test of stationarity in unobserved-components models has much better small-sample behaviour than standard LM stationarity tests. Nyblom & Harvey (2000) is the classical LM ancestor for stochastic trends in this kind of model. A possible second step, if the single-firm test is still weak at \(T=40\), is to share information on \(b\) across the 14 dealers (a hierarchical or pooled persistence), still as a labelling device for the decomposition, not as a forecast.

**Why it matters on our data.** This is the stated caveat Jared already heard: "below about 60 quarters, sticky vs slow mean reversion can't be told apart." The 14-dealer trading-asset panel is 40 quarters, and that is where the large sticky net shifts (UBS+CS, Mizuho, RBC, JPM) were labelled. The variance split and the net-change *attribution* can still be reported; the *word* "sticky" for a single firm at \(T=40\) cannot, until the test is calibrated. At 62 quarters the current AICc rule is already informative (false-sticky 0–18%). The sauce is to get the 40-quarter panel into that reliability band.

**Closest prior work.** Morley, J., Panovska, I. B. & Sinclair, T. M. (2017), "Testing Stationarity with Unobserved-Components Models", *Macroeconomic Dynamics* 21(1):160–182. Nyblom, J. & Harvey, A. (2000), "Tests of Common Stochastic Trends", *Econometric Theory* 16(2):176–199. Our 11-11 analysis 1d is already a Monte Carlo of AICc's error rate; the contribution is to make a calibrated test the formal rule. We did not find a paper that does this inside MARSS for compositional share panels.

**Effort.** M (the bootstrap LR is a known procedure to adapt and pre-register; a hierarchical \(b\) would push it toward L).

**How we would test it.** The same matched-persistence design as 11-11 1d, which already exists: for each dealer, 40 stationary AR(1) series with the real lag-1 and noise, and 40 true random walks, at both \(T=40\) (panel A) and \(T=62\) (panel E4), with the real covariates. **Metric (size):** at \(T=40\), the false "sticky" rate must fall into the band we already treat as acceptable at \(T=62\), namely 0–18% (or, pre-registered, at most 0.20) for the dealers in that table. **Metric (power):** the rate of labelling a true random walk as sticky stays at least 0.50 (the 11-11 powers were 50–80% at \(T=40\) and 57–65% at \(T=62\); we will not claim an improvement on power if size is the binding constraint). **Sanity:** at \(T=62\), size must not get worse than the 0–18% AICc already achieved. No forecast RMSE.

### 3 · New use on our data: joint "who took from whom", and a picture of it

**What it is.** Univariate clr fits "ignore the sum-to-zero link between dealers. A joint MARSS with a structured \(Q\) is the next step" — that is a quote from the 11-11 limitations, and it is the new use. Estimate a joint state \(x_t \in \mathbb{R}^{N}\) for the clr (or ilr) vector, with a process covariance \(Q\) that is the "who took share from whom" parameter, under a sum-to-zero constraint. The GS↔JPM sticky-increment correlation (−0.79, BH \(q = 0.038\)) was computed post-hoc on univariate states; here it is estimated with uncertainty, and plotted as a pair of sticky paths (and, on panel A, as the foreign-IHC versus US-dealer contrast). Visualization is part of the sauce: a single chart that shows, for each dealer or group, the sticky path, the market path, and the off-diagonal associations. Not a forecast.

**Why it matters on our data.** Q1 is about migration between brokers, which is a joint fact. The only pair that survived BH correction on 11-11 was GS↔JPM on equity revenue; no pair survived on the 14-dealer asset panel (best \(q = 0.31\)). A joint model can change both the estimate and the uncertainty, and a visualization is what makes the decomposition usable. This stays on the PROXY until real prime-broker data exists.

**Closest prior work.** Snyder, R. D., Ord, J. K., Koehler, A. B., McLaren, K. R. & Beaumont, A. N. (2017), "Forecasting compositional time series: A state space approach", *International Journal of Forecasting* 33(2):502–512, put Gaussian innovations state-space models on log-ratio market shares and proved invariance to the base series. Their aim was forecasting shares (US automobiles). We would use the same compositional state-space idea for decomposition and visualization only, with the 11-11 circular-shift null retained as the test of association. Holmes, Ward & Wills (2012) already support multivariate MARSS in R; the 11-11 run did not use a structured \(Q\) on shares.

**Effort.** M.

**How we would test it.** Pre-registered, on the E4 PROXY panel first (62 quarters, where labels are more trustworthy). **Metric:** the estimated GS↔JPM association (a correlation or a \(Q\) entry, stated in the plan) has a confidence or bootstrap interval that excludes the clr built-in level of about −0.333, and a circular-shift (or parametric) one-sided p-value that still survives BH among the pre-registered pairs. **Visualization:** a chart of the joint sticky paths whose plotted end-points match the published net sticky changes (GS −0.99, JPM +0.79 in clr, as already reported) to a stated rounding. **Sanity:** a joint model that drops the off-diagonal of \(Q\) should recover the univariate variance splits within a stated tolerance. No forecast comparison. If the interval does *not* exclude −0.333, that is a reported failure of the "GS losses went to JPM" reading, not a reason to change the metric.

**Why Math is the top pick.** The port and the joint picture are worth doing, but the sentence we cannot yet stand behind on the 40-quarter panel is a single-firm "sticky" label. That is what a calibrated short-\(T\) test would buy, and it is what the decomposition is for.

---

## InspectChangepoint

Wang, T. & Samworth, R. J. (2018), "High dimensional change point estimation via sparse projection", *Journal of the Royal Statistical Society: Series B* 80(1):57–83. R package InspectChangepoint 1.2 (last CRAN release recorded on 11-11 as 2022-05), pure R, imports only MASS. Scouted on [11-11](2026-11-11.html), aimed at Q1, same PROXY. Novelty: obscure. Scout verdict: interesting, not recommended for the promote workflow on that day's evidence.

**Found via.** CRAN, [https://cran.r-project.org/package=InspectChangepoint](https://cran.r-project.org/package=InspectChangepoint), seen 2026-11-11 (watchlist "Date seen", and the 11-11 citation). The 11-11 page cites the JRSS-B (2018) article; an exact journal URL was not recorded. An X search that day is recorded as finding "no method leads and no data." A "sources scanned" list like the 11-10 footer was not recorded for 11-11.

**What our runs showed.** The selling point is the "who moved" vector, and the method is very fast (9.6 ms per 14 × 40 panel). On market-adjusted log-ratio *levels* it found 8 breaks in the trading-asset panel, while AR(1)-matched and random-walk surrogates with the same persistence averaged 12.39 and 13.28 breaks (\(P(\ge \text{observed}) = 1.000\)). Those level breaks are what a persistent series does under a test that assumes (too little) dependence; they are not evidence of discrete events. On revenue shares, 12 observed breaks were more than AR(1) surrogates (\(p = 0.005\)) but not more than random walks (\(p = 0.075\)). On first differences (a change in *drift*, the right test for a migration that starts or stops), there were 0 breaks in trading assets and 1 non-significant break in revenue shares (after 2011Q3, GS-loaded; iid and block-of-4 nulls produced that often, \(p = 0.24\) and \(0.22\)). Read with MARSS: gradual persistent drift, not a handful of shocks. Quarterly differences in trading-asset shares are negatively autocorrelated (lag-1 between −0.10 and −0.55, median about −0.43), which the 11-11 page read as quarter-end window dressing. The 11-10 changeforest levels artifact is the same lesson.

### Three avenues

| # | Avenue | Pitch | Effort | Headline test | Pick |
|---|---|---|---|---|---|
| 1 | Engineering | A faithful Python or Rust port, with R InspectChangepoint 1.2 as the oracle, and a built-in persistence-matched null as default output. | M | Break dates and projection vectors match the 11-11 panels; the persistence null is reported on every run. | |
| 2 | Math | A sparse-projection procedure whose critical values are valid under near-unit-root persistence, and that can look for a change in drift (slope), not only a change in mean. | L | Size near a pre-registered α on the same AR(1)/RW surrogates of panel A (original: those surrogates produce *more* breaks than the data); power on a planted sparse shift or slope change. | **Top** |
| 3 | New use on our data | Use the "who moved" vector as a readout at *trend-change* dates for Q1 (start or end of the foreign-IHC retreat and the GS→JPM shift), after a persistence null is passed. | M | Dates and named dealers for those two migrations, clearing a persistence null, compared to Narrowest-Over-Threshold as a baseline. | |

### 1 · Engineering: a faithful port, with the persistence null built in

**What it is.** The published procedure stacks the \(p\) series into \(X\), forms a CUSUM matrix \(T\), estimates a sparse projection by a nuclear-norm / \(\ell_1\) relaxation, and runs a univariate CUSUM on the projected series, recursing with wild binary segmentation. The port reproduces that, with R 1.2 as oracle, then (after parity) can be faster on larger \(p\) or \(n\). The 14 × 40 panel is already 9.6 ms in pure R, so speed is not the 11-11 pain point; maintainability, a default persistence-matched null (the 11-11 2b/2c surrogates), and a place to hang avenue 2 are. Last recorded CRAN release was 2022-05; the 11-11 page noted a small user base.

**Why it matters on our data.** Without the persistence null as a default, the face-value 8 breaks (2018Q4 and the rest) are easy to over-read; 11-11 2a told those stories and 2b took them back. A port that always prints "observed vs AR(1) vs RW vs iid" would have made 2b the headline. The R-only, quietly maintained package is a natural oracle-and-port job, but only useful if the null travels with it.

**Closest prior work.** Wang & Samworth (2018) and their R package are the oracle. We did not find a faithful Python or Rust port with an oracle parity suite.

**Effort.** M (the algorithm is small; the null is already written in the 11-11 scripts).

**How we would test it.** Pre-registered parity: on panels A and E4, break dates and the published top projection loadings (and projected CUSUM values, at the published rounding) match InspectChangepoint 1.2. **Then** the default output of a single call must include the 11-11 2b comparison (observed break count vs iid, AR(1)-matched and random-walk surrogates), and those means must match the published 0.76 / 12.39 / 13.28 (panel A levels) to a stated Monte-Carlo tolerance at the same seed. Speed is secondary at this panel size.

### 2 · Math: Inspect that is valid under persistence, including a change in drift (top pick)

**What it is.** Two closely related modifications, because our levels failed one assumption and our scientific question wanted the other.

(i) *Size under persistence.* The 11-11 page said noise is assumed independent over time, and that is what we tested. Wang & Samworth (2018) also discuss an extension to short-range dependent Gaussian processes. Our share *levels* have lag-1 persistence of about 1 (a unit root), which is not short-range dependence, and that is where the test broke (8 observed vs 12.4–13.3 on persistence-matched surrogates). The sauce is a sparse-projection CUSUM whose critical values (or whose prewhitened / long-run-variance studentization) are valid for local-to-unity or unit-root panels of this shape — or, equivalently, a theorem plus a default that refuses to report level breaks unless they beat the persistence-matched surrogate distribution we already computed. Block permutation (Kirch 2007) is a candidate for short-range errors; it is not, by itself, a solution at a unit root.

(ii) *A change in drift.* Sticky migration is a change in *slope* (a trend that starts or stops), not a jump in the mean of the level. The 11-11 run already applied Inspect to first differences and found nothing significant. The math improvement is to put a piecewise-linear (slope-change) model inside the sparse-projection step, so the "who moved" vector \(\hat v\) is the direction of a *drift* change, with a test that has the right size under the observed negative autocorrelation of differences (median lag-1 about −0.43). Closest existing method for the "when" of a slope change, without a "who" vector, is Narrowest-Over-Threshold (Baranowski, Chen & Fryzlewicz 2019), already on the 11-11 watchlist.

**Why it matters on our data.** Every face-value level break failed a persistence-matched null. The drift test that is the right Q1 question found 0 significant breaks. A method that can say "these dealers started or stopped a migration at this date," with a test that does not light up on a random walk, is what Inspect was supposed to be for Q1 and is not, yet, on this PROXY.

**Closest prior work.** Wang & Samworth (2018), including their short-range-dependence extension, which does not cover unit-root levels. Baranowski, R., Chen, Y. & Fryzlewicz, P. (2019), "Narrowest-over-threshold detection of multiple change points and change-point-like features", *JRSS-B* 81(3):649–672, for piecewise-linear features. Kirch (2007) for block-permutation critical values under short-range dependence. We did not find a sparse-projection "who moved" method with proven size at near-unit-root persistence, or a published Inspect extension to slope changes.

**Effort.** L.

**How we would test it.** Reuse the 11-11 surrogate design (200 level surrogates, 300 drift surrogates). **Size:** on AR(1)-matched and random-walk surrogates of panel A, the fraction of series with at least as many breaks as a pre-registered threshold (or the false-discovery of "significant" breaks at a stated \(\alpha\)) is at most 0.10. The original levels test is badly off in the other direction (surrogates have *more* breaks, \(p = 1.000\)). **Power:** plant a sparse mean shift or a sparse slope change of a stated size (we would pre-register a magnitude on the order of the face-value 2018Q4 share moves — JPM +1.82 pp, MS −1.23 pp, GS +1.02 pp — as a *planted* alternative, not as a claimed real break) in otherwise persistence-matched series, and require a pre-registered power (for example at least 0.80) to flag a break within ±1 quarter and to load on the planted dealers. **Sanity:** on the real first-differenced panels, if no planted break is present, we do not require a discovery; a calibrated non-rejection is an acceptable and already-suggested reading (gradual drift).

### 3 · New use on our data: "who moved" at Q1 trend-change dates

**What it is.** Once a dependence-valid trend-change procedure exists (avenue 2, or NOT for the dates plus Inspect only as a projection readout), apply it to the Q1 PROXY to date the *start or end* of two already-described gradual migrations — the foreign-IHC retreat on trading assets (13.8% → 5.9%) and the GS→JPM equity-revenue shift (52.3% → 23.1% and the sticky correlation −0.79) — and to name the dealers in the projection. This is a visualization and a "who" label on a trend, not a forecast, and not a claim of a mean jump. Compare dates to Narrowest-Over-Threshold (Baranowski, Chen & Fryzlewicz 2019) as the "when only" baseline already on the watchlist.

**Why it matters on our data.** MARSS told us the migrations were sticky and gradual; Inspect-on-levels told us stories about 2018Q4 and other dates that the null took back; Inspect-on-differences did not significantly date a start. Q1 still wants a date and a "who" if a calibrated trend-change test can provide them. If it cannot, the honest picture remains "gradual, no discrete start," which is worth locking in.

**Closest prior work.** Baranowski, Chen & Fryzlewicz (2019) for dating piecewise-linear changes; Wang & Samworth (2018) for the projection. We did not find an application that combines the two on a compositional dealer-share panel.

**Effort.** M (S if it is only a script around avenue 2 or around `not`).

**How we would test it.** Pre-registered: (i) the persistence or slope-change null of avenue 2 (or a stated NOT-based null) must pass before dates are read; (ii) if a date is declared, the projection's top loadings should include the dealers the 11-11 MARSS net-change already named (foreign IHCs and JPM/GS on assets; GS and JPM on E4), as a concordance metric (for example, at least two of the top four loadings match the pre-registered set); (iii) NOT's dates, if any, are a baseline for "when," not a "who." A calibrated "no date" is a pass of the *procedure*, and would be reported as agreeing with 11-11 2c. No forecast metric.

**Why Math is the top pick.** A port of a test that is invalid on our share levels would only reproduce the 8-versus-12.4 artifact more conveniently. The extraordinary step is a "who moved" procedure we can believe under the persistence we actually have.

---



---

## codyn

Hallett, Jones, MacDonald, Jones, Flynn, Ripplinger, Slaughter, Gries & Collins (2016), "codyn: An r package of community dynamics metrics", *Methods in Ecology and Evolution* 7(10):1146–1151, doi:10.1111/2041-210X.12569. Package v2.0.6 (2026-09-18, Apache-2.0). Scouted on the [2026-11-12 ad hoc](2026-11-12-adhoc.html) exotic run, aimed at [Q1](QUESTIONS.md). Novelty: niche, from community ecology. Status: recommended for the promote workflow — not promoted, no `APPROVAL.md`.

**Found via.** Journal, *Methods in Ecology and Evolution* (named in the exotic-mandate venue list), 2026-11-12, field: community ecology. Paper: <https://besjournals.onlinelibrary.wiley.com/doi/10.1111/2041-210X.12569>. Also used: <https://cran.r-project.org/package=codyn>, the temporal-diversity vignette, and the NCEAS news note <https://www.nceas.ucsb.edu/news/new-r-code-helps-understand-community-dynamics>. An SSRN search did not surface this package. X was not searched for this edition.

**What our runs showed.** On the PROXY Y-9C panels (same as 11-11; no raw private data), US dealer *volumes* co-move: Schluter VR = 4.45 on 14-dealer trading assets against a 999-draw cyclic-shift null of 0.44–2.00, and 2.36 on big-4 equity trading revenue against 0.57–1.66. The eight foreign IHCs, alone, do not (VR = 0.73, inside 0.29–2.19). Share composition walks in one direction (Collins rate of change 0.00138 and 0.00473, both p = 0.001 vs cyclic-shift). Incidence turnover is identically 0 (closed balanced panel). Mean rank shift is modest (0.385 and 0.238) and is *not* larger than the cyclic-shift null; on E4 it is significantly smaller (p≤ = 0.002), which we treat as a description of gradual change because the Hallett 2014 cyclic shift wraps a trending series and inflates that null. VR on shares is a numerical zero (4.07×10⁻¹⁷ on panel A), as the identity requires. Rank clocks make the GS→JPM equity-revenue swap (52.3% → 23.1% vs 14.5% → 43.4%) and the UBS+CS collapse (rank 7 → 14) visible next to the usual line plot.

### Three avenues

| # | Avenue | Pitch | Effort | Headline test | Pick |
|---|---|---|---|---|---|
| 1 | Engineering | A faithful Python or Rust port of rank clocks, VR with cyclic-shift, and rate-of-change, with codyn 2.0.6 as oracle, then speed for a Form ADV-scale panel. | M | Parity on today’s numbers (VR 4.4537 on A; rates 0.001379 and 0.004727; MRS 0.3846 and 0.2377), then 10×–100× wall time on a larger panel. | |
| 2 | Math | A compositionally valid variance ratio in ilr (or clr) coordinates — official VR on shares is 0 — and a rank-shift null that does not wrap trending series. | L | On simulated 40-quarter panels, correct size under a market factor and power ≥ 0.80 on a planted sticky swap (official VR-on-shares stays 0; official cyclic-shift MRS is inflated by the wrap). | **Top** |
| 3 | New use on our data | Rerun the same clocks, VR and rate-of-change on Form ADV Schedule D prime-broker client counts, once built, and colour the clock by market regime. | S | Whether the GS→JPM clock and a rate-of-change that beats the same null recur on actual prime-broker relationships. | |

### 1 · Engineering: a port with the R package as oracle

**What it is.** A faithful Python or Rust implementation of the metrics we actually ran — rank clocks (Collins et al. 2008), Schluter VR with the Hallett 2014 cyclic-shift null, Collins rate of change, mean rank shift, and turnover — with codyn 2.0.6 as the oracle, then a speed pass for a Form ADV-scale panel. The R package is maintained and small; the work is parity and scale, not a new statistic.

**Why it matters on our data.** Today’s 14×40 and 4×62 panels ran in 129 seconds, mostly in 999-draw nulls. A Form ADV panel (many funds × brokers, longer histories) would feel that. We did not find a Python port of these exact temporal metrics with an oracle suite.

**Closest prior.** Hallett et al. (2016) and the package itself. We did not find a published Python or Rust port with oracle parity on these functions.

**Effort.** M.

**How we would test it.** Pre-registered parity on this proxy: VR 4.453678 on panel A raw amounts (null interval 0.4376–2.0026 at seed 20261112, 999 draws); rate of change 0.001378931 and 0.004726503; mean rank shift 0.3846154 and 0.2377049; turnover identically 0. Then a wall-time comparison on a stated larger panel, 10×–100× as a target, not as a Q1 claim. No forecast metric.

### 2 · Math, in detail (top pick)

**What it is.** Two related gaps we actually hit. (i) Official VR on shares is identically zero, because the share total is 1. A Schluter-style ratio (or a related compensatory metric) in an ilr basis would be compositionally valid and would answer Q1 in share space, which is where the question lives. (ii) The Hallett 2014 cyclic shift is the right null for VR, but on a trending series it wraps the end onto the start and creates an artificial rank jump, so the MRS null is too high. A null that does not wrap — for example a stationary bootstrap of increments — is needed before MRS can be tested fairly.

**Why it matters on our data.** We verified VR-on-shares = 4.07×10⁻¹⁷ on panel A, and we could not use the official tool to test compensatory *share* dynamics, only raw-volume synchrony. On E4, observed MRS 0.238 vs wrap-around null 0.367 (p≤ = 0.002) cannot be read as a formal rejection.

**Closest prior.** Lovell et al. (2015) already refuse raw covariance on the simplex (that is method 2 of the same edition). We did not find a published Schluter-style VR in ilr coordinates with a cyclic-shift null, or a published rank-shift null that avoids wrap-around on trending series. Hallett et al. (2014) is the official VR null we would keep for volumes.

**Effort.** L.

**How we would test it.** Simulate 40-quarter share panels under a common market factor (no sticky swap) and under a planted GS→JPM-style swap. The new share-space metric has a false-positive rate in a pre-registered band around α, and power of at least 0.80 on the planted swap. Official VR-on-shares remains 0 and is reported as a negative control. Official cyclic-shift MRS is a baseline we already know is conservative in the wrap direction. No forecast metric.

### 3 · New use, in detail

**What it is.** The method is already pointed at Q1; the next data is the constraint. Rerun unchanged on Form ADV Schedule D §7.B.(1) prime-broker relationship counts, and colour clock rays by a VIX (or NFCI) high/low split.

**Why it matters.** Zero turnover and a 14-firm closed panel are by construction. Real entry and exit, and real prime-broker relationships, are what Q1 asked for.

**Closest prior.** Today’s 1a–1c pipeline, unchanged.

**Effort.** S, once the panel exists; the data build is separate.

**How we would test it.** The GS–JPM reordering and a rate-of-change above the cyclic-shift null, or an honest non-recurrence, on that panel. Plans only.

**Why Math is the top pick.** A port of a VR that cannot be used on shares would only make today’s identity more convenient. The extraordinary step is a compensatory-share metric we can actually apply to Q1.

---

## Lovell proportionality (ρ)

Lovell, Pawlowsky-Glahn, Egozcue, Marguerat & Bähler (2015), "Proportionality: A Valid Alternative to Correlation for Relative Data", *PLoS Computational Biology* 11(3):e1004075, doi:10.1371/journal.pcbi.1004075. Package paper: Quinn, Richardson, Lovell & Crowley (2017), "propr: An R-package for Identifying Proportionally Abundant Features Using Compositional Data Analysis", *Scientific Reports* 7:16520, doi:10.1038/s41598-017-16520-0. The CRAN package was archived on 2022-11-10 (last version 4.2.6); today’s numbers are from a from-paper implementation, identity-tested, not from propr as an oracle. Scouted on the [2026-11-12 ad hoc](2026-11-12-adhoc.html) exotic run, aimed at [Q1](QUESTIONS.md). Novelty: obscure, from compositional data analysis / genomics. Status: recommended for the promote workflow — not promoted, no `APPROVAL.md`.

**Found via.** Journal, *PLoS Computational Biology*, 2026-11-12, field: compositional data analysis / genomics. Paper: <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1004075>. Found while looking for a compositional alternative to correlation, after the exotic mandate named chemometrics and compositional geochemistry and after `coda.base` was already on the 11-11 watchlist. Also used: Quinn et al. 2017, <https://www.nature.com/articles/s41598-017-16520-0>, and the CRAN archive record. An SSRN search turned up Greenacre’s compositional-data review (SSRN 3800686) but not this method. X was not searched for this edition.

**What our runs showed.** Algebraic identity tests all passed (exact proportionality gives ρ = 1 and VLR = 0; VLR is identical on a composition and on the same amounts times a varying total; ρ is symmetric). On the four-firm equity-revenue proxy, JPM–GS ρ = −0.698 (cyclic-shift p = 0.007, BH q = 0.021) and JPM–MS ρ = −0.554 (p = 0.001, q = 0.006). After residualizing clr on VIX, 4-quarter Nasdaq return, the BAA–Treasury spread and industry growth, JPM–GS becomes *more* anti-proportional (−0.882, p = 0.006, q = 0.036), the only partial pair that survives BH; JPM–MS shrinks to −0.253 and is no longer significant (p = 0.172). JPM–GS is stable across windows (−0.63, −0.68, −0.64); JPM–MS flips from +0.62 in 2011–15 to about −0.52 later. On the 14-dealer panel, Pearson on raw shares often overstates association (Citi–UBS+CS −0.673 vs ρ −0.071; MS–RBC +0.745 vs +0.163); 28 of 91 pairs have raw cyclic-shift p ≤ 0.05 and none survive BH at 0.05. Clr R² on the market is 67% (MS), 62% (BAC), 52% (JPM), 29% (GS), in the same direction as the 11-11 MARSS split, under a different model.

### Three avenues

| # | Avenue | Pitch | Effort | Headline test | Pick |
|---|---|---|---|---|---|
| 1 | Engineering | A maintained Python or Rust library with identity tests, a cyclic-shift (not iid) permutation, and BH, validated against the published formulas. CRAN propr is archived. | M | The identity suite already run, plus parity on E4 JPM–GS ρ = −0.6976, then speed on a wider panel. | |
| 2 | Math | A formal partial-ρ given market factors, with a persistence-aware null whose size is demonstrated at T = 40 and T = 62. Today’s 2c is the prototype. | L | On simulated panels, partial ρ is near 0 when a pair only co-moves through the market, and stays negative when they swap independently of it; raw ρ does not make that cut. | **Top** |
| 3 | New use on our data | Once prime-broker or Form ADV shares exist, run market-partial ρ on a short, pre-registered pair list (JPM–GS, foreign vs US), not on all 91 pairs after the fact. | S | Recurrence of today’s signed, BH-surviving JPM–GS partial ρ, or an honest non-recurrence. | |

### 1 · Engineering: a maintained library with the right null

**What it is.** The formulas are a few lines; the product is a maintained Python or Rust package with identity tests, a cyclic-shift default null, and BH. Closest prior: Quinn et al. 2017 and the archived propr, which had an iid permutation and FDR. We did not find a maintained port whose default null is a cyclic shift.

**Why it matters.** CRAN propr has been archived since 2022-11-10. Today’s numbers depend on a one-off implementation. A Form ADV panel would also want speed and a correct null, not an iid shuffle.

**Effort.** M.

**How we would test it.** The identity suite already in `m2_propr.py` must pass. Parity on this proxy: E4 JPM–GS ρ = −0.697629 (seed 20261112). Then a wall-time comparison on a stated wider panel. No forecast metric.

### 2 · Math, in detail (top pick)

**What it is.** Analysis 2c already draws the Q1 distinction — JPM–GS gets more anti-proportional after the market is removed (−0.698 → −0.882), JPM–MS less so (−0.554 → −0.253) — but it is a prototype, not a theorem. The sauce is a partial-ρ given market factors, with a cyclic-shift (or block) null whose size is demonstrated at T = 40 and T = 62.

**Why it matters.** That distinction is the Q1 payoff of the edition. Without a size result, 2c is a pattern on one proxy.

**Closest prior.** propr’s `pcor.bshrink` (partial correlation with basis shrinkage, recommended in the propr documentation for p ≫ n), which is partial *correlation* after a log-ratio, not partial ρ, and is not aimed at a short, persistent time series with a named covariate set. We did not find a formal “partial ρ given covariates” with a time-series null.

**Effort.** L.

**How we would test it.** Simulate share panels (i) with a common market factor and no residual swap, (ii) with a residual GS→JPM-style swap orthogonal to the market. At a pre-registered α, partial ρ’s false-positive rate on (i) is in a stated band, and power on (ii) is at least 0.80 at T = 62 and is reported honestly at T = 40. Raw ρ must not be allowed to pass (i). No forecast metric.

### 3 · New use, in detail

**What it is.** A short, pre-registered pair list on real prime-broker or Form ADV shares, using market-partial ρ and a cyclic-shift null.

**Why it matters.** The 91-pair FDR on panel A already left no pair standing. Q1 is about named brokers, not a fishing expedition. The limiting ingredient is the data.

**Closest prior.** Today’s 2c pipeline, with BH replaced by a pre-registered list.

**Effort.** S, once the panel exists.

**How we would test it.** JPM–GS partial ρ negative and BH-significant (or significant on the pre-registered list) on the real PB series, or a clear miss, reported as such. Plans only.

**Why Math is the top pick.** A maintained port of raw ρ would still leave “is this the market or a sticky swap” as a prototype. The extraordinary step is a size-correct partial-ρ, which is what turned today’s JPM–GS and JPM–MS into opposite answers.



## ecotraj

De Cáceres, Coll, Legendre, Allen, Wiser, Fortin, Condit & Hubbell (2019), "Trajectory analysis in community ecology", *Ecological Monographs* 89:e01350. Sturbois et al. (2021), *Ecological Modelling* 440:109400. Djeghri et al. (2026), *Ecological Monographs* 96(2):e70058. CRAN ecotraj 1.2.2. Scouted on the [2026-11-12 scheduled edition](2026-11-12.html). Novelty: niche. Status: recommended for the promote workflow — not promoted. Plans only; grounded in that run; no further fits were run to write these plans.

**Found via.** Journal, *Ecological Monographs* / the ecotraj package documentation, 2026-11-12 scheduled exotic scout, field: community ecology. Paper: [https://doi.org/10.1002/ecm.1350](https://doi.org/10.1002/ecm.1350). Also used: [https://emf-creaf.github.io/ecotraj/](https://emf-creaf.github.io/ecotraj/), [https://cran.r-project.org/package=ecotraj](https://cran.r-project.org/package=ecotraj), Sturbois et al. 2021 ([doi:10.1016/j.ecolmodel.2020.109400](https://doi.org/10.1016/j.ecolmodel.2020.109400)), Djeghri et al. 2026 ([doi:10.1002/ecm.70058](https://doi.org/10.1002/ecm.70058)). Not codyn. X and SSRN were not the discovery path.

**What our runs showed.** On 14-dealer trading-asset shares, directionality 0.577 beats a sign-flip null (p = 0.027) and a persistence-matched AR(1) (p = 0.001). Residualizing clr *levels* on market covariates hid the sticky walk (residual sign-flip p = 0.994). Residualizing *increments* finds it: residual dir 0.595, p = 0.008; residual net 3.81 vs market 0.54; market steps explain 16% of step energy. On equity revenue, residual net is a GS→JPM swap (GS −1.16, JPM +1.03 clr) but residual directionality is not significant (p = 0.365) and the overall path fails a sign-flip null (p = 0.664). The built-in random-order null is too weak (p = 0.001 on both panels). DSPD clusters of 13 stress episodes put Lehman in a class of its own; 9- vs 15-month window Spearman 0.96.

### 1 · Engineering (effort M)

A faithful Python or Rust port of `trajectoryDirectionality`, the increment sign-flip null, and DSPD, with ecotraj 1.2.2 as oracle, then a speed pass for a Form ADV-scale panel. We did not find a published Python port with an oracle suite. **Test:** parity on A dir 0.577301, E4 dir 0.431413, A residual-increment dir 0.595092 (seed 20261112, 999 draws), then a wall-time comparison on a stated larger panel. No forecast metric.

### 2 · Math (top pick, effort L)

An increment-level market/residual trajectory split that is compositionally valid and whose sign-flip test has the right size. Closest prior: De Cáceres et al. (2019) define directionality on a single trajectory; they do not split steps into covariate and residual sub-trajectories. We did not find a published increment-level market/residual ETA procedure with a demonstrated size at T = 40 and 62. **Test:** simulate share panels (i) with a common market factor and no residual walk, (ii) with a planted sticky swap orthogonal to the market. Residual directionality’s false-positive rate on (i) is in a pre-registered band around α; power on (ii) is at least 0.80 at T = 62 and is reported honestly at T = 40. The level-residualization procedure must not be allowed to pass (ii) if it fails (i) the way it did today. No forecast metric.

**Why Math is the top pick.** A port of today’s tool would still leave the increment vs level split as a prototype, and that split is what made the sticky walk visible.

### 3 · New use on our data (effort S)

Keep the stress-episode DSPD map as a recurring graph, and rerun the increment split unchanged on Form ADV prime-broker counts. **Test:** recurrence of a directional residual path on activity-like counts, and of a wiggly-but-sticky GS→JPM residual net on revenue-like counts, or an honest miss. Plans only.

## lphom

Pavía & Romero (2024), "Improving Estimates Accuracy of Voter Transitions. Two New Algorithms for Ecological Inference Based on Linear Programming", *Sociological Methods & Research* 53(3):1491–1533 (online 2022), doi:10.1177/00491241221092725. Romero, Pavía, Martín & Romero (2020), *Journal of Applied Statistics* 47:2711–2736. CRAN lphom 0.3.5.7. Scouted on the [2026-11-12 scheduled edition](2026-11-12.html). Novelty: obscure. Status: interesting — not promoted. Plans only; grounded in that run; no further fits were run to write these plans.

**Found via.** Journal, *Sociological Methods & Research*, 2026-11-12 scheduled exotic scout, field: ecological inference. Paper: [https://doi.org/10.1177/00491241221092725](https://doi.org/10.1177/00491241221092725). Also used: [https://cran.r-project.org/package=lphom](https://cran.r-project.org/package=lphom), Romero et al. 2020 ([doi:10.1080/02664763.2020.1804842](https://doi.org/10.1080/02664763.2020.1804842)). This run used baseline `lphom()`, not the 2024 tslphom/nslphom estimators. X and SSRN were not the discovery path.

**What our runs showed.** On a single closed panel of consecutive quarters the transfer matrix is not identified: deterministic bounds have median width 0.88 on the big-4 equity-revenue panel (63% of cells wider than 0.80). The implied GS→JPM cell is 0, which contradicts MARSS, residual Lovell ρ, and ecotraj’s residual net. A no-migration AR(1) already looks like ~20% quarterly churn (observed migration 10.3% is *lower* than that null, p = 0.992). A planted 1% GS→JPM flow is not recovered (499 sims, n = 200 steps, median L1 error 0.68; lphom better than least squares in 60% of draws). Product-year units (54) are a better design but homogeneity error stays high (HETe 28) and the GS→JPM cell is not significant against a shuffle (p = 0.116). High- vs low-VIX splits of P are not significant.

### 1 · Engineering (effort M)

Wrap tslphom and nslphom, the deterministic bounds, and a planted-truth harness so an unidentified run fails loudly instead of returning a tidy heatmap. **Test:** replicate today’s vacuous E4 bounds (median width 0.88) and planted L1 error (median 0.68), then show tighter bounds once real units are supplied. No forecast metric.

### 2 · Math (effort L)

A transfer estimator whose null accounts for persistence, and whose interval is not [0, 1] on a single compositional path. Closest prior: Romero et al. (2020) give deterministic bounds; Pavía & Romero (2024) improve accuracy when many units exist. We did not find a published LP (or Bayesian) transfer estimator designed for one persistent compositional time series. **Test:** on simulated persistent panels with no true flow, coverage of a pre-registered interval for off-diagonal cells; power on a planted 1% GS→JPM flow at T = 62. No forecast metric.

### 3 · New use on our data (top pick, effort M once the panel exists)

Form ADV Schedule D filers as the voting units: each fund’s prime-broker affiliation is a real unit, which is the design lphom is built for and the free route to Q1’s missing data. The blocker is the panel build, not a new statistic. **Test:** informative bounds (median width clearly below 0.5) and a pre-registered GS→JPM (or foreign vs US) flow that either recurs or honestly does not. Plans only.

**Why New use is the top pick.** Today’s failure is a missing-units problem. A better estimator on the same single path will still be weakly identified. The extraordinary step is to give the method the data it was designed for.


## ebnm

Willwerscheid, Carbonetto & Stephens (2025), "ebnm: An R Package for Solving the Empirical Bayes Normal Means Problem Using a Variety of Prior Families", *Journal of Statistical Software* 114(3):1–33, doi:10.18637/jss.v114.i03. CRAN ebnm 1.1-42 (ashr 2.2-63, mixsqp 0.3-54). Scouted on the [2026-11-13 scheduled edition](2026-11-13.html), aimed at [Q2](QUESTIONS.md). Novelty: niche outside genomics. Status: recommended for the promote workflow — not promoted. Plans only. They are grounded in that run on SYNTHETIC mock ZBB data, and no further fits were run to write them.

**Found via.** Journal, *Journal of Statistical Software*, [https://www.jstatsoft.org/article/view/v114i03](https://www.jstatsoft.org/article/view/v114i03), web search 2026-11-13, field: statistical genetics. Also used: [https://github.com/stephenslab/ebnm](https://github.com/stephenslab/ebnm), [https://cran.r-project.org/package=ebnm](https://cran.r-project.org/package=ebnm). X and SSRN were not the discovery path.

**What our runs showed.** Pooling deviations from segment × function means cuts 2025-level log RMSE from 0.146 to 0.108 (Corning mock) and from 0.138 to 0.109 (Morgan Stanley mock). The normal prior does worse (0.119 / 0.114). Programs that are alone in their group get slightly worse (0.110 → 0.120 Corning; 0.093 → 0.096 Morgan Stanley). For year-on-year change, lfsr < 0.05 calls 91 and 200 programs at 0% and 1.5% wrong sign, versus BH's 14 and 28; lfsr is calibrated. For "stated growth, actually declining", shrinkage adds nothing over a z-score (peer-relative AUC 0.768 vs 0.777 Corning; 0.777 vs 0.775 Morgan Stanley). Fits take 0.003–0.6 s.

### 1 · Engineering (effort M)

A Rust core for the scale-mixture (ash) and point-normal fits: the mixsqp mixture-weight solve, posterior means and SDs, and lfsr, with a thin Python binding. R ebnm 1.1-42 is the oracle. We did not find a maintained Rust port. **Test:** on today's inputs, log-likelihood −145.7808 (Corning, ash) and −238.8506 (Morgan Stanley, ash), and posterior means within 1e-6. Then wall time against R's 0.03 s per fit, at a stated 10,000-fit bootstrap.

### 2 · Math (effort M–L)

A covariate-moderated prior: \(\theta_j \sim g(\cdot \mid z_j)\), where \(z_j\) are text-derived features (stated category, intent, driver). Closest prior work: Ignatiadis & Wager, "Covariate-Powered Empirical Bayes Estimation", arXiv:1906.01611. **Why:** one global prior made programs alone in their group slightly worse than their own number. **Test:** on non-family programs, beat both the own number (0.110 / 0.093) and global ash (0.120 / 0.096) on both mocks, with no loss on families (0.101 / 0.113).

### 3 · New use on our data (top pick, effort S)

Each budget cycle, publish one column per program: the shrunk change, its interval, and its lfsr. That turns "which of these 1,000 moves are real?" into a ranked, calibrated list. **Test:** on a mock regenerated with a new seed (and later on real data), a wrong-sign rate ≤ 5% among lfsr < 0.05 calls, at least 3× BH's call count, and lfsr bins calibrated within ±5 points.

**Why New use is the top pick.** It is the strongest result today: 6–7× BH's calls at ≤ 1.5% wrong sign, with no tuning and millisecond fits. It needs no new math to be useful.

---

## DenseLines

Moritz & Fisher (2018), "Visualizing a Million Time Series with the Density Line Chart", arXiv:1808.06019 (cs.HC). Reference code by the first author: [line-density-rust](https://github.com/domoritz/line-density-rust) (BSD-3, commit 083890c) and [line-density](https://github.com/domoritz/line-density) (JS/WebGL). Scouted on the [2026-11-13 scheduled edition](2026-11-13.html), aimed at Q2.5 and Q2.4. Novelty: obscure outside visualization research. Status: interesting — not promoted. Plans only, grounded in that run.

**Found via.** arXiv, [https://arxiv.org/abs/1808.06019](https://arxiv.org/abs/1808.06019), web search 2026-11-13, field: visualization / HCI. Code from the author's own GitHub (the library-author route). X and SSRN were not the discovery path.

**What our runs showed.** The NumPy port matches the Rust reference pixel for pixel: max relative difference 2.1e-7 at 5,000 series, which is float32 rounding. It is 10–120× slower (62.2 s vs 0.50 s at 10,000 series). The reference makes a column NaN whenever any series does not cover it, so both mocks render as entirely NaN (274 and 361 partial-span programs). Arc-length normalisation barely matters at 5–6 points per series: noisy-decile ink is 12.0% vs 10.7%, and Wasserstein distance to the true-path chart is 0.055 vs 0.053. A residual brush recovers 75% of the hidden AI-demand group at 51% precision, and 94% recall with a text keyword. The brush disappears at ≥ 6 px smoothing.

### 1 · Engineering (top pick, effort S–M)

A Rust core with gap-safe columns, per-series weights and a live-count channel, plus a Python binding. The reference's rasteriser and normalisation are kept exactly. **Test:** relative difference ≤ 1e-6 against commit 083890c on full-span inputs (today's port: 2.1e-7), zero NaN columns on both mocks, and ≤ 2× the reference's time at 10,000 series.

**Why Engineering is the top pick.** Start/stop is the normal case in a budget portfolio, and today the reference cannot draw it at all. The fix is small and fully testable against the original.

### 2 · Math (effort M)

Posterior DenseLines: replace each noisy path with ebnm posterior draws (weight 1 / number of draws), so the density shows where programs probably are, not where noise put them. No published prior work found for this combination. **Test:** a lower Wasserstein distance to the true-path chart than today's 0.053 (Corning) and 0.035 (Morgan Stanley), and no false branch on a mock with clusters switched off.

### 3 · New use on our data (effort S)

Residual DenseLines plus a text keyword as a hidden-group finder. Text and chart find different members of the same group. **Test:** a bandwidth-free branch test (dip-style, with a year-shuffle null) that keeps recall ≥ 0.7 at precision ≥ 0.5 on both mocks at any smoothing from 2 to 8 px.

---

## CRQA (crqa)

Coco, M. I. & Dale, R. (2014), "Cross-recurrence quantification analysis of categorical and continuous time series: an R package", *Frontiers in Psychology* 5:510, doi:10.3389/fpsyg.2014.00510; Coco, M. I., Mønster, D., Leonardi, G., Dale, R. & Wallot, S. (2021), "Unidimensional and Multidimensional Methods for Recurrence Quantification Analysis with crqa", *The R Journal* 13(1):112–130, doi:10.32614/RJ-2021-062. CRAN crqa 2.1.0. Scouted on the [2026-11-14 scheduled edition](2026-11-14.html) (interrupted, completed 2026-11-15), aimed at [Q1](QUESTIONS.md#q1). Novelty: niche outside cognitive science and nonlinear dynamics. Status: interesting — not promoted. Plans only, grounded in that run on public aggregates.

**Found via.** Package registry, CRAN, [https://cran.r-project.org/package=crqa](https://cran.r-project.org/package=crqa), and *The R Journal*, [https://journal.r-project.org/articles/RJ-2021-062/](https://journal.r-project.org/articles/RJ-2021-062/). Picked 2026-11-14 (installed from CRAN 2:18–2:21 PM EST per install logs); the discovery path before that was not recorded by the interrupted run; links re-verified 2026-11-15. Field: cognitive science.

**What our runs showed.** Weekly financing fails and the DVP−tri-party spread are anti-recurrent in the same week (0.287 vs a 0.19–0.25 shift band, p = 0.011; familywise over 27 lags 0.085; no lead/lag asymmetry). Rolling: significant in 52/96 windows from late 2018 to mid-2025, none of the 15 windows ending after July 2025. Form PF prime-broker growth: no familywise link in 8 tests. Form PF "reverse repo" growth leads DVP volume growth by ~4 months (p = 0.001). The interrupted run's windowed test used full-plot RR, which is \(\sum_s \hat p^a_s \hat p^b_s\) for categorical states and therefore identical under every shift (20.0006 observed and shifted; p = 1 in all windows). DET barely exceeds its null (10/96 windows, by < 1 point). A full CRQA costs 8.4 s at n = 4,000; the weekly nulls took 143 s on 8 workers.

### 1 · Engineering (effort S)

A Rust lag-profile engine: \(\mathrm{DRP}(k)=\frac{1}{n-|k|}\sum_t \mathbf 1[a_t=b_{t+k}]\) is \(O(nL)\), so the 999-shift null can be done in one pass instead of rebuilding an \(n\times n\) plot per shift; thin Python binding; crqa 2.1.0 `drpfromts` as the oracle. Closest prior work: PyRQA (Rawald et al., OpenCL) computes full plots and RQA measures, not shift-null lag profiles. **Test:** exact parity (difference 0) on the 8 weekly and 12 monthly profiles from the 11-14 page, and the full weekly null in < 1 s (R: 143 s on 8 workers).

### 2 · Math (top pick, effort M)

An order-aware CRQA test. Use only alignment-dependent statistics (\(rr_0\), the lag profile, a lead−lag contrast), control the family over lags and rolling windows with max-T, and replace the wrap-around circular shift with stationary-bootstrap or AR-matched surrogates so trending, persistent series keep their dependence without the end-to-start splice. Closest prior work: surrogate testing for recurrence measures in the nonlinear-dynamics literature (e.g. twin surrogates), and Coco & Dale's shuffled baselines; we found no categorical CRQA test with familywise lag control and a persistence-matched null. **Why:** the interrupted run fell into the shift-invariant-RR trap, and DET added almost nothing. **Test:** size 5% ± 1.5 points on 2,000 simulated independent AR(1) pairs at the persistence of our weekly series, and power ≥ 0.8 for a planted same-week coupling of the 2021–22 size; circular shift as the baseline.

### 3 · New use on our data (effort M)

Joint "stress-state" recurrence across the four Q1 legs: top-quintile states of financing fails, the DVP−tri-party spread, Form PF "reverse repo" growth and CFTC TFF leveraged-fund Treasury positioning, with multidimensional CRQA (crqa 2.x) or joint recurrence. **Test:** on a pre-registered episode list (March 2020, March 2023, late 2025), joint recurrence above a block-shift null at p < 0.05, or an honest miss (fails and the spread already came apart in late 2025).

**Why Math is the top pick.** The method's value here depends entirely on a null that is right; today's first pass shows how easily it is not.

---

## IDR (isodistrreg)

Henzi, A., Ziegel, J. F. & Gneiting, T. (2021), "Isotonic distributional regression", *Journal of the Royal Statistical Society Series B* 83(5):963–993, doi:10.1111/rssb.12450 (arXiv:1909.03725). CRAN isodistrreg 0.6.0 (2026-08-21; Rust core). Scouted on the [2026-11-14 scheduled edition](2026-11-14.html) (interrupted, completed 2026-11-15), aimed at [Q3](QUESTIONS.md#q3). Novelty: niche outside forecast verification. Status: recommended for the promote workflow — not promoted. Plans only.

**Found via.** Package registry, CRAN, [https://cran.r-project.org/package=isodistrreg](https://cran.r-project.org/package=isodistrreg), and arXiv, [https://arxiv.org/abs/1909.03725](https://arxiv.org/abs/1909.03725). Picked 2026-11-14 (installed from CRAN per install logs); discovery path before that not recorded; links re-verified 2026-11-15. Field: probabilistic weather forecasting.

**What our runs showed.** Leave-one-test-year-out CRPS skill vs climatology (360 firm-years, 40 firms): projected pre-tax income rank 15.0%, drawdown rank 3.9% (both p = 0.003 vs a within-year shuffle). 2021–2025: SCB −1.9% (37.9% at the 2.5% floor; Spearman 0.92 with drawdown), drawdown 7.0%, pre-tax 11.3%, SCB + drawdown as a 2-D partial order 5.4% vs OLS 10.6%. Raw payout/RWA: IDR beats OLS-normal (5.8% vs −2.2%; 9.5% vs 0.3%). A 2013–19 fit transfers forward (7.0%), not back (−6.1%). Timing: 1-D 1.0 s at n = 6,000; 2-D 13.2 s at n = 1,000. The rerun reproduced the 11-14 partial output exactly.

### 1 · Engineering (effort M)

A Python binding (PyO3) to the package's own Rust core, with R isodistrreg 0.6.0 as the oracle, and a faster 2-D partial-order solve. Closest prior work: a separate Python IDR by E.-M. Walz ([github.com/evwalz/isodisreg](https://github.com/evwalz/isodisreg)), not checked for parity. **Test:** CRPS parity ≤ 1e-10 on all 13 leave-one-year-out folds from the 11-14 page; 2-D fits at n = 1,000 under 1 s.

### 2 · Math (top pick, effort M)

A monotone stress index: learn \(\theta(x)=\alpha^\top x\) over projected pre-tax income, drawdown, loan losses and SCB, then IDR on the index (a distributional single index model), with a firm-block permutation null instead of the within-year shuffle. Closest prior work: Henzi, Kleger & Ziegel (2023), *JASA* 118(541):489–503; Balabdaoui, Henzi & Looser, arXiv:2310.13973. **Why:** with two covariates the partial order is too weak at n = 132, and IDR lost to OLS (5.4% vs 10.6%). **Test:** LOYO CRPS skill above both the best single-covariate IDR (15.0% full sample; 11.3% in 2021–25) and OLS on the same covariates, firm-block p < 0.05.

### 3 · New use on our data (effort S)

Q3.4 and Q3.5: the same LOYO IDR on dividends/RWA and net buybacks/RWA separately, and, for 2014–2019, the Adverse-minus-Severely-Adverse drawdown gap as a covariate. **Test:** skill > 0 and above the shuffle 95th percentile per response, with a stated prediction that buybacks carry the stress gradient and dividends do not.

**Why Math is the top pick.** The SCB-vs-path answer is already clear; the open problem is combining several stress outputs without losing IDR's tuning-free calibration.

---

## Convergent cross mapping (pyEDM)

Sugihara, G., May, R., Ye, H., Hsieh, C., Deyle, E., Fogarty, M. & Munch, S. (2012), "Detecting causality in complex ecosystems", *Science* 338:496–500; Ye, H., Deyle, E. R., Gilarranz, L. J. & Sugihara, G. (2015), "Distinguishing time-delayed causal interactions using convergent cross mapping", *Scientific Reports* 5:14750, doi:10.1038/srep14750. pyEDM 2.5.7 (Sugihara Lab). Scouted on the [2026-11-15 scheduled edition](2026-11-15.html), aimed at [Q1](QUESTIONS.md#q1) (Q1.5, Q1.1). Novelty: exotic-transfer (fisheries and population ecology). Status: interesting — not promoted. Plans only.

**Found via.** Chosen from the ecology causal-inference literature; package located by web search on 2026-11-15: GitHub [https://github.com/SugiharaLab/pyEDM](https://github.com/SugiharaLab/pyEDM) and [https://sugiharalab.github.io/EDM_Documentation/ccm_/](https://sugiharalab.github.io/EDM_Documentation/ccm_/). Field: ecology.

**What our run showed.** Weekly 2019-01–2025-12 (n = 364). Fails → DVP−tri-party spread ρ = 0.33 and TFF leveraged-fund net short → spread ρ = 0.25, both converging, shift-null p = 0.005 (the floor with 200 surrogates), Holm 0.05, stable across halves. Positioning ↔ fails: no cross-map skill (p = 0.21/0.47) while linear Granger rejects both ways (p = 0.001/0.004). Links into DVP volume only after mid-2022. Full run 148 s single-threaded; one curve 1.36 s.

### 1 · Engineering (top pick, effort S–M)

Neighbour reuse for surrogate nulls. In a driver-shift test the responder's shadow manifold \(M_Y\) is fixed; only the predicted values \(x_{t_i}\) move. Compute the \(E+1\) neighbours and weights of every library point once, then each surrogate is a weighted gather, \(O(nk)\) instead of a neighbour search. Rust core, thin Python binding, pyEDM 2.5.7 as oracle (parity, then speed). Closest prior work: cppEDM (Sugihara Lab, C++) recomputes neighbours per call; we found no implementation that reuses them across surrogates. **Why it matters here:** today's two best links sit exactly at the 200-surrogate floor (Holm 0.05); 10,000 surrogates would settle them. **Test:** ρ parity ≤ 1e-12 on all 10 directions at full library (sample-free), and the 10 × 200 null in < 1 s (today 148 s).

### 2 · Math (effort M)

A familywise partial-CCM network: partial cross mapping (condition the cross-map estimate on the part of the driver transmitted through the other legs), with persistence-preserving surrogates and max-T control over all edges of the 4-node Q1 graph. Closest prior work: Leng et al. (2020), *Nature Communications* 11:2632 (partial cross mapping; R implementation in tEDM). **Test:** on simulated 4-node chains at our persistence, size 5% ± 1.5 points and indirect edges removed ≥ 80% of the time; then whether positioning → spread survives conditioning on fails.

### 3 · New use on our data (effort S)

Rolling 2-year CCM across the late-2025 fails–spread switch-off seen by CRQA (Q1.2–Q1.3): does fails → spread fade first, or does positioning → spread take over? **Test:** pre-registered windows and episodes, surrogate null per window, Holm across windows; an honest miss counts.

**Why Engineering is the top pick.** The method's two best results are limited by the cost of the null, not by data; making surrogates nearly free changes what we can claim tomorrow.

---

## Seriation and event dates (kairos + tabula)

Frerebeau, N. (2026), *kairos* (R, CRAN 2.3.0), doi:10.5281/zenodo.5653896; *tabula* 3.3.2, JOSS doi:10.21105/joss.01821; Bellanger, L. & Husi, P. (2012), *Journal of Archaeological Science* 39(4):777–790, doi:10.1016/j.jas.2011.06.031; Porčić, M. (2013), *Journal of Archaeological Science* 40(12):4552–4559, doi:10.1016/j.jas.2013.07.013; Desachy, B. (2004), *Revue archéologique de Picardie* 3(1):39–56. Scouted on the [2026-11-15 scheduled edition](2026-11-15.html), aimed at [Q1](QUESTIONS.md#q1) (Q1.4). Novelty: exotic-transfer / obscure (archaeology, tesselle project). Status: recommended for the promote workflow — not promoted. Plans only.

**Found via.** Web search for archaeological seriation software on 2026-11-15: [https://packages.tesselle.org/kairos/](https://packages.tesselle.org/kairos/) (Codeberg: [codeberg.org/tesselle/kairos](https://codeberg.org/tesselle/kairos)) and [https://joss.theoj.org/papers/10.21105/joss.01821.pdf](https://joss.theoj.org/papers/10.21105/joss.01821.pdf). Field: archaeology.

**What our run showed.** 101 months × 9 OFR venue × tenor segments. Seriated order vs calendar Spearman −0.96; Porčić 248 modes vs random 5th percentile 286 (p < 0.001), coefficient 0.52; CA axis 1 = 69% inertia. Walk-forward event-date clock (train ≤ 2022) MAE 1.06 y vs 1.92 naive. Form PF total borrowing growth leads mix speed 3–6 months, r = 0.56/0.54, Holm p = 0.009. Segment order across halves Kendall 0.28. The clock jumps ~1 year at OFR's 2025-08-14 tenor-bucket split.

### 1 · Engineering (effort S)

A faithful NumPy port of CA seriation, the Porčić mode-count test and the Bellanger–Husi event model, with the permutation test in Rust; kairos 2.3.0 as oracle (parity, then speed). Closest prior work: the R packages themselves; IDSS (Lipo, Madsen & Dunnell 2015, Python) is a different, deterministic seriation, not a port. **Test:** CA coordinates ≤ 1e-10 up to sign, event dates ≤ 1e-8, identical mode counts under shared permutations; then a 10,000-permutation test on 2,000 daily rows in < 1 s.

### 2 · Math (top pick, effort M)

A taxonomy-robust mix clock with a time-series null. Treat re-defined categories (OFR's ≤30-day bucket → 2–7 + 8–30 days) as supplementary CA columns linked by an aggregation constraint \(\sum_{j\in g} F_{\cdot j}\) so the clock is defined on a common coarsening, and replace the event model's independent-deposit intervals with a moving-block bootstrap over months. Closest prior work: supplementary-row/column CA (dimensio `sup_col`); Bellanger & Husi (2012) intervals assume independent assemblages; we found no event-date model handling taxonomy changes. **Test (pre-registered):** the 2025-08 jump (−0.51 → +0.50 y) falls below 0.15 y, and walk-forward MAE does not exceed 1.06 y.

### 3 · New use on our data (effort S)

Collateral-mix (tri-party Treasury / agency / corporate / other) and positioning-mix (TFF open interest by trader type) clocks for Q1.4–Q1.5: is the Form PF lead specific to venue and tenor? **Test:** Form PF lead 3 and 6 vs clock speed, circular-shift p < 0.05 after Holm, stated in advance; today's venue × tenor result as reference.

**Why Math is the top pick.** The clock is the useful output, and both known failure points (taxonomy change, dependent months) are in its math, not its code.

---

## Mean-variance portfolio effect and Taylor's power law (ecofolio)

Anderson, S. C., Cooper, A. B. & Dulvy, N. K. (2013), "Ecological prophets: quantifying metapopulation portfolio effects", *Methods in Ecology and Evolution* 4:971–981, doi:10.1111/2041-210x.12093. ecofolio 0.1.0 (Sean C. Anderson, GPL-2). Scouted on the [2026-11-16 scheduled edition](2026-11-16.html#ecofolio), aimed at [Q2](QUESTIONS.md#q2) (Q2.3, Q2.4), SYNTHETIC mock ZBB data. Novelty: exotic-transfer (fisheries and metapopulation ecology). Home-field verdict: promising but thin. Status: interesting — not promoted. Issue [#62](https://github.com/jgridifier/research-lab/issues/62). Plans only.

**Found via.** GitHub (single-author repo), found 2026-11-16 by searching for metapopulation portfolio-effect code: [https://github.com/seananderson/ecofolio](https://github.com/seananderson/ecofolio). Paper summary read at [https://doi.org/10.1111/2041-210x.12093](https://doi.org/10.1111/2041-210x.12093). Field: ecology.

**What our run showed.** Taylor z = 1.67 (Corning mock, 778 balanced programs) and 1.77 (MS mock, 1,404). Average-CV PE 3.36 / 3.25 and diversification ratio 3.14 / 3.10 vs mean-variance PE 0.99 / 1.15. On noise-free true levels: average-CV 1.54 / 2.63, mean-variance 0.25 / 0.47. Quadratic Taylor variant unstable (34.7 on Corning). Year-shuffle null p = 0.001 on both. As a hidden-group screen it loses to mean pairwise correlation. Vectorised PE matches `pe_mv` to 1e-15 at 0.1 ms vs 215 ms.

### 1 · Engineering (effort S–M)

A ragged-panel port. ecofolio requires a complete program × year matrix (24–28% of mock programs dropped). Port all six `pe_mv` types, `pe_avg_cv` with BCa bootstrap, `fit_taylor` and `synchrony` to NumPy with a Rust core. Handle entrants and exiters by fitting Taylor's law on each program's observed years, with weights by degrees of freedom. ecofolio is the oracle on complete panels. Closest prior work: the package itself; none found for ragged panels. **Why it matters here:** real budget books churn every cycle. **Test:** parity ≤ 1e-10 on `pinkbr` and 1,000 random complete subsets; then a 999-shuffle null on 1,404 programs in < 1 s.

### 2 · Math (top pick, effort M)

A noise-corrected Taylor's law and portfolio effect. Observed detrended variance is \(v_i = v_i^{true} + \sigma^2_{i,noise}\). Budget and actual are two noisy readings of the same program, so their disagreement estimates \(\sigma^2_{i,noise}\) (method-of-moments, pooled across programs of similar size with ebnm). Fit \(\log(v_i - \hat\sigma^2_{i}) = \log a + z\log m_i\) on the corrected variances. Then partition variability program → segment → firm into α/β/γ components. Closest prior work: Wang & Loreau (2014), *Ecology Letters* 17:891–901 (α/β/γ variability, with Taylor's z in the appendix); Cohen & Xu (2015), *PNAS* 112:7749–7754 (sampling-based Taylor's law). We found no noise-corrected portfolio effect in a short search. **Why it matters here:** noise inflated the average-CV PE from 1.54 to 3.36 on the Corning mock. **Test:** on both mocks plus 20 new-seed mocks, the corrected PE is closer to the true-level PE (absolute log error) in ≥ 80% of firm × segment cells; pre-registered.

### 3 · New use on our data (effort S)

Stability cost of FY2026 decision packages (Q2.3/Q2.4). Recompute z and the mean-variance PE under the minimum, current and enhanced package scenarios in `decision_packages.csv`. Closest prior work: none found. **Test:** PE change per scenario vs 999 random same-cost package swaps, stated in advance.

**Why Math is the top pick.** Today's headline (CV-based diversification overstates stability) is partly a noise artefact; correcting for noise decides how much of it survives on real books.

---

## Probabilistic index models (pim)

Thas, O., De Neve, J., Clement, L. & Ottoy, J.-P. (2012), "Probabilistic index models", *JRSS-B* 74(4):623–671, doi:10.1111/j.1467-9868.2011.01020.x. pim 2.0.4 (CRAN, 2025-01-08). Scouted on the [2026-11-16 scheduled edition](2026-11-16.html#pim), aimed at [Q3](QUESTIONS.md#q3) (Q3.1, Q3.2, Q3.4, Q3.5), public data. Novelty: niche / exotic-transfer (biostatistics). Home-field verdict: well established. Status: recommended for the promote workflow — not promoted. Issue [#63](https://github.com/jgridifier/research-lab/issues/63). Plans only.

**Found via.** CRAN, found 2026-11-16 while searching for rank-based regression with pairwise effect sizes: [https://cran.r-project.org/web/packages/pim/index.html](https://cran.r-project.org/web/packages/pim/index.html). Abstract read at the OUP and Ghent biblio pages. Field: biostatistics.

**What our run showed.** Within-test-year pairs, 360 firm-years. Per one-IQR difference: SA pre-tax income PI 0.68 (Holm 0.02); SA drawdown 0.40 alone, 0.50 with pre-tax income held. SCB alone 0.46 (p = 0.20). The Adverse–SA gap adds nothing (p = 0.12). Dividends carry the stress ranking before 2020 (0.36, Holm 0.02); buybacks weakly after (0.44, p = 0.034, Holm 0.27). OLS on payout/NI loses 43% of its slope after trimming 2% of ratios; PIM < 2%. FEVData WMW reproduction exact.

### 1 · Engineering (effort M)

A streaming within-block PIM fitter. The estimating equation \(\sum_{(i,j)\in\mathcal{P}} Z_{ij}\,(I_{ij} - \operatorname{expit}(Z_{ij}^\top\beta)) = 0\) with \(Z_{ij} = X_j - X_i\) sums over within-year blocks. A Rust core can batch refits for permutations and firm bootstraps without materialising pair matrices. pim 2.0.4 is the oracle. Closest prior work: pim itself (dense pseudo-observation design); none found for block-streaming. **Test:** β and SE parity ≤ 1e-8 on today's 29 models; 10,000 within-year permutations of a 2-covariate model on 360 firm-years in < 2 s.

### 2 · Math (effort M)

Firm-clustered inference. pim's sandwich treats firm-years as independent; firms repeat across 13 test years. Derive a two-way (firm × year) U-statistic variance and combine it with the bias-reduced bootstrap of Amorim et al. (2018), *CSDA* 121:137–148. Closest prior work: Amorim et al. (2018) for small samples; none found for clustering across blocks in a short search. **Test:** simulation at our design (40 firms × 13 years, 18–35 per year, firm random effects): 95% coverage within ±1.5 points, against the sandwich and the firm-block bootstrap.

### 3 · New use on our data (top pick, effort S)

Text versus numbers as a probabilistic index (Q2.2). Within each subsegment of the mock ZBB data, fit \(P(g_A \le g_B \mid \text{stated labels}) = \operatorname{expit}((L_B - L_A)^\top\beta)\), where g is realized growth and L the stated intent, cost type and discretionary flags. Then score each program by how often its pairwise orderings contradict the fitted index. Closest prior work: the 2026-11-13 peer-comparison flag (AUC 0.78 on the MS mock). **Test:** AUC against the planted mismatch key, beating 0.78, pre-registered.

**Why New use is the top pick.** It is small, it carries a well-established tool straight into the open Q2.2 sub-question, and it has a ready benchmark to beat.

---

## Event coincidence analysis (ECA)

Donges, J. F., Schleussner, C.-F., Siegmund, J. F. & Donner, R. V. (2016), *EPJ Special Topics* 225(3):471–487, doi:10.1140/epjst/e2015-50233-y; CoinCalc 2.0 (GitHub, Siegmund et al., arXiv:1603.05038). Scouted on the [2026-11-17 scheduled edition](2026-11-17.html#eca), aimed at [Q1](QUESTIONS.md#q1) (Q1.1, Q1.2, Q1.5), public aggregates. Novelty: exotic-transfer (climate-impact science). Home-field verdict: promising but thin. Status: proposed (recommend) — not promoted. Issue [#70](https://github.com/jgridifier/research-lab/issues/70). Research card: [m/eca.html](m/eca.html). Plans only.

**Found via.** Web search 2026-11-17 14:20 ET ("event coincidence analysis Donges 2016 precursor trigger coincidence rate CoinCalc R package") → [arXiv:1603.05038](https://arxiv.org/abs/1603.05038), [github.com/JonatanSiegmund/CoinCalc](https://github.com/JonatanSiegmund/CoinCalc). Field: climate-impact science.

**What our run showed.** 26% of financing-fails spike weeks come exactly one week after a big leveraged-fund unwind (vs ~10% chance, circular-shift p = 0.008); same/previous week 38% vs 18% (Holm p = 0.0096 over 48); builds show nothing; reverse direction not significant. Poisson test FPR 9.2–9.4% at nominal 5% on clustered series. Monthly Form PF: no link. Paper examples reproduced exactly; NumPy port at 5e-14 parity with CoinCalc.

### 1 · Engineering (effort S)

A vectorised ECA engine with clustering-aware nulls. With prefix sums \(c_B(t)=\sum_{s\le t}B_s\), a coincidence for \(A\) event \(t\) is \(c_B(t-\tau)-c_B(t-\tau-\Delta T-1)>0\); a circular shift is an index offset, so \(R\) surrogates are one gather. CoinCalc 2.0 is the oracle (its `shuffle`/`surrogate` options errored in ts mode on our data). Closest prior work: CoinCalc; pyunicorn event-series module. **Test:** parity ≤ 1e-12 on both paper examples and our 48 tests; waiting-time surrogate p within Monte-Carlo error of CoinCalc's; a 12-series grid (132 pairs × 6 lags × 2 rates × 4,999 surrogates) in under 10 s.

### 2 · Math (effort M)

An analytic null for clustered events. For a stationary two-state Markov event chain with rate \(\pi\) and no-event stay probability \(p_{00}\), \(P(\text{no event in a window of } w)=(1-\pi)p_{00}^{w-1}\), replacing \((1-w/T)^{N}\); use the effective number of independent \(A\) clusters \(N_A(1-p^A_{11})\) or a Markov-modulated Poisson–binomial tail. Closest prior work: Donges et al. (2016) tests with a prescribed inter-event-time distribution; Odenweller & Donner (2020), *PRE* 101:052213 (normalisation and boundary corrections). No closed-form Markov null found. **Test:** false-positive rate 4–6% at nominal 5% on 2,000 shifted pairs per Q1 pair (Poisson: 9.2%); power ≥ the 4,999-shift test on planted couplings.

### 3 · New use on our data (top pick, effort S)

Conditional ECA (Q1.2, Q1.5): does "fails spike one week after an unwind" survive when weeks with a VIX spike or a DVP-spread spike are held out? \(r_p(A\mid B,\neg C)\) over \(A\) events with no \(C\) event in the window; null shifts \(B\) with \(A, C\) fixed (CoinCalc's `CC.ceca.ts` exists; no paper read for it). **Test (pre-registered):** lag 1, \(\Delta T=0\), conditioning separately on VIX and DVP-spread top-10% weeks; conditional precursor rate above its circular-shift 95th percentile in both, Holm over two.

**Why New use is the top pick.** It is one afternoon of work and it answers the obvious objection to today's headline (a common volatility shock) directly on the open Q1 sub-questions.

---

## STATIS multi-table analysis

Lavit, C., Escoufier, Y., Sabatier, R. & Traissac, P. (1994), "The ACT (STATIS method)", *CSDA* 18(1):97–119; Abdi, H., Williams, L. J., Valentin, D. & Bennani-Dosse, M. (2012), *WIREs Comp Stat* 4:124–167, doi:10.1002/wics.198. ade4 1.7.24 (CRAN). Scouted on the [2026-11-17 scheduled edition](2026-11-17.html#statis), aimed at [Q3](QUESTIONS.md#q3) (Q3.3, Q3.5), public data. Novelty: niche / exotic-transfer (sensory science, ecology). Home-field verdict: well established. Status: proposed (interesting). Issue [#71](https://github.com/jgridifier/research-lab/issues/71). Research card: [m/statis.html](m/statis.html). Plans only.

**Found via.** Web search 2026-11-17 14:20 ET ("DISTATIS STATIS Abdi multiple distance matrices compromise RV coefficient DistatisR") → [doi:10.1002/wics.198](https://doi.org/10.1002/wics.198); ade4 [pta reference](https://adeverse.github.io/ade4/reference/pta.html) at 14:23 ET.

**What our run showed.** 13 exercises × 7 variables: era split (2013–19 vs 2020–25) exact p = 0.023 (modified RV 0.016), best contiguous cut 2021 (exploratory), leave-one-year-out 9 of 13 below 0.05. No single pair familywise significant (largest drawdown ~ loan losses, max-T p = 0.11). Year-departure bootstrap invalid (observed RV above its band in 6 of 13 years). NumPy core at 3e-13 parity with ade4.

### 1 · Engineering (effort M)

An unbalanced-panel multi-table engine (STATIS, COVSTATIS, PTA, DISTATIS) with masks for entering and leaving objects: \(\mathrm{RV}_M(S_a,S_b)\) on the shared objects \(M_a\wedge M_b\); exact era permutations and block bootstraps built in. ade4 is the oracle. Closest prior work: ade4 `statis`/`pta`, DistatisR (balanced only). **Test:** parity ≤ 1e-12 with ade4 on balanced data; the mask path identical on balanced data; the Q2 MS mock (1,840 programs × 5 years) in under 1 s.

### 2 · Math (top pick, effort M)

A reliability-corrected RV. Split-half reliability per year, \(\hat\rho_k=\overline{\mathrm{RV}(S^h_k,S^{h'}_k)}\), stepped up \(\rho_k=2\hat\rho_k/(1+\hat\rho_k)\); corrected \(\mathrm{RV}^c_{ab}=\mathrm{RV}_{ab}/\sqrt{\rho_a\rho_b}\) (capped at 1) on the modified RV. Closest prior work: Smilde et al. (2009), *Bioinformatics* 25(3):401–405; Josse, Pagès & Husson (2008), *CSDA* 53(1):82–91. No split-half disattenuated RV found. **Test:** simulation at our design (13 tables, 18–35 objects, 7 variables, planted break): bias within ±0.01, 95% coverage 93–97%, planted break year found in ≥ 80% of runs at a 5% false-flag rate.

### 3 · New use on our data (effort S)

Partial triadic paths on the Q2 mock budgets (Q2.2, Q2.4): fiscal years as tables of programs × features; path length \(L_i=\sum_k\|F_{k+1,i}-F_{k,i}\|\) flags quiet category changes; trajectory clusters flag hidden co-movers. Closest prior work: ade4 partial triadic analysis; no budget application found. **Test:** SYNTHETIC mocks only: AUC vs the planted category-switch key ≥ 0.75 and above a raw feature-change baseline; new-seed confirmation.

**Why Math is the top pick.** Today's one failed check (which single year departs) failed because of RV's small-sample bias; fixing it turns an era-level result into year-level answers for Q3.3.

---

## STEM short time-series clustering

Ernst, J., Nau, G. J. & Bar-Joseph, Z. (2005), "Clustering short time series gene expression data", *Bioinformatics* 21 Suppl. 1:i159–i168, doi:10.1093/bioinformatics/bti1022; Ernst, J. & Bar-Joseph, Z. (2006), "STEM: a tool for the analysis of short time series gene expression data", *BMC Bioinformatics* 7:191, doi:10.1186/1471-2105-7-191. STEM 1.3.15 (Java, GPL-3 per its home page). Scouted on the [2026-11-18 scheduled edition](2026-11-18.html#stem), aimed at [Q2](QUESTIONS.md#q2) (Q2.3, Q2.4, Q2.5; Q2.2 miss), SYNTHETIC mock data. Novelty: exotic-transfer (genomics). Home-field verdict: well established. Status: proposed (interesting). Issue [#74](https://github.com/jgridifier/research-lab/issues/74). Research card: [m/stem.html](m/stem.html). Plans only.

**Found via.** Web search 2026-11-18 14:26 ET ("STEM Short Time-series Expression Miner Ernst Bar-Joseph download jar sample data") → [ernstlab.github.io/STEM](https://ernstlab.github.io/STEM/), [ISMB 2005 supplement](https://ernstlab.github.io/STEM/ISMB2005_Supplement/). Field: genomics.

**What our run showed.** 7 and 5 of 50 shapes real on the Corning-like and MS-like mocks; 1 and 0 with years shuffled (k-means still returns 10 and 5 clusters). Budget as a same-year replicate (exploratory): share of programs on their noise-free shape 0.31 → 0.47 and 0.75 → 0.82. Planted groups: k-means with the same k matches or beats STEM on 5 of 7; text-vs-numbers flag loses to an OLS slope. Paper simulation reproduced in 20 of 20 seeds; G27: 10 significant shapes (printed 9 or 10), filter count 2,137 vs 2,243 printed. NumPy port identical to the jar on counts and expected counts.

### 1 · Engineering (effort S)

A display-free STEM core. With unit and shape vectors centred and scaled once, \(\rho(v_g^\pi,p_j)=\tilde v_{g\pi}^\top\tilde p_j\): one \((N\times T)(T\times m)\) product per ordering; \(T!\le720\) products for 10,000 programs is about \(2\times10^9\) multiply-adds (computed). stem.jar is the oracle (it needs an X display even in batch mode). Closest prior work: STEM itself; our port in `runs/2026-11-18/stem/stem_port.py`. **Test:** counts, expected counts and significant shapes identical to the jar on G27 and both mocks; 10,000 × 6 with all 720 orderings in under 5 s.

### 2 · Math (effort M)

Replicate-aware assignment: \(a_{gt}=\mu_{gt}+\varepsilon_{gt}\), \(b_{gt}=\mu_{gt}+\beta+\eta_{gt}\); under shape \(j\), \(\mu_g-\mu_{g0}=\lambda_g p_j\), \(\lambda_g>0\) integrated out to give \(P(j\mid a_g,b_g)\); counts and expected counts use the posterior, with both readings shuffled by the same ordering. Closest prior work: STEM's repeat handling (median of repeats, repeat-correlation filter). No posterior-assignment version found. **Test:** share on the true shape ≥ 0.55 (Corning-like; 0.47 now) and ≥ 0.85 (MS-like; 0.82 now) with ≤ 1 real shape on shuffled data.

### 3 · New use on our data (top pick, effort S)

Text enrichment per real shape (Q2.2, Q2.4): hypergeometric \(P(X_{jk}\ge x)\) for term \(k\) in shape \(j\), Bonferroni or STEM's label-shuffling correction. Closest prior work: STEM's GO enrichment (actual-size and expected-size). **Test:** for every planted group whose text reveals it, its archetype term enriched in at least one real shape at Bonferroni p < 0.01 on both mocks; on shuffled copies at most one term–shape pair passes Bonferroni 5%.

**Why New use is the top pick.** It joins the text and numbers halves of Q2 at the level a reviewer reads (shapes), reuses STEM's main home-field use, and is a day of work.

---

## Storm hysteresis index

Lloyd, C. E. M., Freer, J. E., Johnes, P. J. & Collins, A. L. (2016), "Technical Note: Testing an improved index for analysing storm discharge–concentration hysteresis", *Hydrology and Earth System Sciences* 20:625–632, doi:10.5194/hess-20-625-2016; Vaughan, M. C. H. et al. (2017), *Water Resources Research* 53, doi:10.1002/2017WR020491. Scouted on the [2026-11-18 scheduled edition](2026-11-18.html#hysteresis-index), aimed at [Q1](QUESTIONS.md#q1) (Q1.1, Q1.2, Q1.5), public aggregates. Novelty: exotic-transfer (catchment hydrology). Home-field verdict: established, light on inference. Status: proposed (interesting). Issue [#75](https://github.com/jgridifier/research-lab/issues/75). Research card: [m/hysteresis-index.html](m/hysteresis-index.html). Plans only.

**Found via.** Web search 2026-11-18 14:26 ET ("concentration discharge hysteresis index Lloyd 2016 HESS Zuecco 2016 hysteresis index comparison Vaughan 2017 R package") → [Lloyd et al. 2016 PDF](https://hess.copernicus.org/articles/20/625/2016/hess-20-625-2016.pdf), [Vaughan et al. 2017](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1002/2017WR020491). Field: catchment hydrology.

**What our run showed.** 13 fails storms 2019–2026: DVP − tri-party spread mean HI −0.17 (6 of 13 ≤ −0.2, none ≥ +0.2; p = 0.042, Holm 0.126); post hoc, quarter-end weeks masked: −0.08 (p = 0.35). DVP volume, leveraged-fund positioning and the daily repo leg: no loop. Walk-forward: limb term +0.5% RMSE vs ARDL (miss). Lloyd Fig. 1 values reproduced exactly.

### 1 · Engineering (effort S)

A storm-loop module: storm finder, Lloyd HI, FI, loop area, circular-shift and block nulls, weekly or daily. Limb crossings of \(\hat Q\) are fixed per storm, so each surrogate is a gather \(C^{\uparrow}(q_j)=(1-w_j)C_{i_j}+w_jC_{i_j+1}\). Closest prior work: loadflux (R; SHI, AHI); the Tabo–Jacobs–Breuer reproducibility script (Lloyd HI, loop area, FI); neither has a null. **Test:** Lloyd Fig. 1 exact; sine loops ±0.575; 13 storms × 4,999 shifts in under 2 s (today about 19 s).

### 2 · Math (top pick, effort M)

A calendar-locked null: shift \(C\) only by whole quarters, \(s\in\{13k\}\), so quarter-end weeks stay aligned; 32 shifts on 436 weeks (smallest p ≈ 0.03, computed), refined by within-quarter block permutation of non-quarter-end weeks. Closest prior work: seasonal block bootstraps in climate; none found with this index. **Test:** the spread loop counts as real only if the mean HI is below the 5th percentile of the calendar-locked null (one-sided, today's sign) and stays negative with the 44 quarter-end weeks masked.

### 3 · New use on our data (effort S)

Loops around leveraged-fund unwinds (Q1.5): storms on cumulative unwind size around each bottom-10% week from the 11-17 ECA run; fails as the response; clockwise (positive HI) = fails rise after positioning moves. Closest prior work: the 11-17 ECA card (#70). **Test:** HI > 0 in at least two thirds of unwind episodes, mean HI beating the circular-shift null at p < 0.05, repeated without March 2020.

**Why Math is the top pick.** Today's only near-result (p = 0.042) mostly disappears when quarter-ends are masked; a locked null settles whether any storm-time asymmetry remains without throwing data away.

---

## Partial-order ranking (Hasse diagrams, exact rank probabilities)

Schoch, D. (2018), "Centrality without indices: partial rankings and rank probabilities in networks", *Social Networks* 54:50–60, doi:10.1016/j.socnet.2017.12.003; netrankr 2.0.0 (CRAN, C++); exact algorithm De Loof, De Meyer & De Baets (2006), *Fundamenta Informaticae* 71:309–321 (cited, not read); Hasse diagram technique from environmental chemistry (Brüggemann and co-authors). Scouted on the [2026-11-19 scheduled edition](2026-11-19.html#poset-ranking), aimed at [Q3](QUESTIONS.md#q3) (Q3.1, Q3.2, Q3.3), public data. Novelty: exotic-transfer (network science, environmental chemistry). Home-field verdict: well established (exact; small applied literature). Status: proposed (recommend). Issue [#79](https://github.com/jgridifier/research-lab/issues/79). Research card: [m/poset-ranking.html](m/poset-ranking.html). Plans only.

**Found via.** Web search 2026-11-19 14:20 ET ("netrankr R package partial rankings rank probabilities lattice of ideals Schoch") → [netrankr exact_rank_prob](https://schochastics.github.io/netrankr/reference/exact_rank_prob.html), [CRAN manual](https://cran.r-project.org/web/packages/netrankr/netrankr.pdf). Field: network science / environmental chemistry.

**What our run showed.** 13 severely adverse exercises, 360 firm-years: dominance concordance with payout/RWA 0.715 of 2,203 pairs (p = 0.0002); 55% of pairs per year are trade-offs, where payouts follow SA pre-tax income (0.639) and run against the loan-loss rate (0.409), which an equal-weight composite averages to 0.552; 2021–25 path-vs-SCB disagreement pairs follow the path (0.789, p = 0.001); 74% of dominance relations persist year to year, 1.9% reverse. Walk-forward miss: 0.36 vs OLS 0.46, ARDL 0.67, SARIMAX 0.65. netrankr vignette reproduced; our Python lattice port matches netrankr to 1.4×10⁻¹³.

### 1 · Engineering (effort M)

A Rust lattice-of-ideals engine with exact big-integer counts, tolerance dominance and width-aware ordering, netrankr as oracle. Cost \(O(|\mathcal I|\,n)\) with \(|\mathcal I|\le\prod_c(|c|+1)\le(n/w+1)^w\) over a chain cover of width \(w\) (Dilworth); level-by-level memory; Bubley–Dyer MCMC beyond width ~15. Closest prior work: netrankr's C++ `exact_rank_prob`/`mcmc_rank_prob`. **Test:** within 10⁻¹² of netrankr on 13 years + 20 random posets; width-12, n = 60 exact in under 1 s; MCMC within 0.01 expected rank.

### 2 · Math (top pick, effort M)

Noise-aware dominance: \(u\preceq_\varepsilon v\iff x_{vj}-x_{uj}\ge\varepsilon_j\ \forall j\) (still a partial order), \(\varepsilon_j\) from year-to-year firm-level variation; probabilistic version averages exact rank probabilities over posets drawn from \(x_u\sim N(\hat x_u,\Sigma)\); payout tests on pairs with \(P(u\prec v)\ge0.9\). Closest prior work: noise and uncertainty in partial-order ranking (*J. Chemometrics*, doi:10.1002/cem.2764) and a fuzzy posetic toolbox (*Annals of OR* 2024, doi:10.1007/s10479-024-06352-3) — search snippets only, not read; none applied to stress tests. **Test:** kept share of dominance relations ≥ 0.85 (0.74 now) with ≥ 50% of ordered pairs retained; concordance on robust pairs ≥ 0.70 at p < 0.01; null: same procedure on within-year-shuffled indicators.

### 3 · New use on our data (effort S)

Trade-off resolution for the payout mix (Q3.5): \(A_j^{(m,r)}\) for dividends vs net buybacks, 2013–19 vs 2020–25; contrast \(\Delta_j\); within-year shuffle that moves both payout channels together. Closest prior work: none found; the 11-16 PIM run (drawdown link moved to buybacks after 2020). **Test:** some \(|\Delta_j|\ge0.08\) with Holm p < 0.05 over 3 indicators × 2 regimes.

**Why Math is the top pick.** The headline numbers rest on exact dominance, and a quarter of relations dissolve the next year. Showing the 72% concordance and the trade-off split survive a noise margin is what makes them usable.

---

## Phylogenetic signal and LIPA (phylosignal)

Keck, F., Rimet, F., Bouchez, A. & Franc, A. (2016), "phylosignal: an R package to measure, test, and explore the phylogenetic signal", *Ecology and Evolution* 6(9):2774–2780, doi:10.1002/ece3.2051; phylosignal 1.3.1 (CRAN, C++). Benchmark: Münkemüller et al. (2012), *Methods in Ecology and Evolution*, doi:10.1111/j.2041-210x.2012.00196.x. Scouted on the [2026-11-19 scheduled edition](2026-11-19.html#phylo-signal), aimed at [Q2](QUESTIONS.md#q2) (Q2.1, Q2.2, Q2.3), SYNTHETIC mock data. Novelty: exotic-transfer (comparative biology). Home-field verdict: well established (K, λ); LIPA promising but thin. Status: proposed (interesting). Issue [#80](https://github.com/jgridifier/research-lab/issues/80). Research card: [m/phylo-signal.html](m/phylo-signal.html). Plans only.

**Found via.** Web search 2026-11-19 14:20 ET ("phylosignal R package local indicator of phylogenetic association LIPA Keck 2016 Ecology and Evolution") → [Keck et al. 2016](https://onlinelibrary.wiley.com/doi/10.1002/ece3.2051), [fkeck/phylosignal](https://github.com/fkeck/phylosignal/). Field: comparative biology / community ecology.

**What our run showed.** Label tree λ 0.52 vs 1.22 noise-free (Corning-like) and 0.78 vs 1.12 (MS-like); K −91% and −64%. Scrubbed-text tree λ 0.35 and 0.57. Relatives' mean beats per-program OLS growth by 7.2% and 14.3% RMSE (ARDL(1) similar; "no change" best on Corning-like). Misses: LIPA on mismatch (AUC 0.59, 0.53 vs OLS 0.74, 0.65) and drift (0.55, 0.47); category-cell flag finds planted groups as well. Brownian check reproduced (mean K 1.03; median λ 1.00).

### 1 · Engineering (effort M)

Linear-time K, λ, I and LIPA on large trees: one post-order pass gives \(\log|C_\lambda|\), \(\mathbf1^\top C_\lambda^{-1}\mathbf1\), \(\mathbf1^\top C_\lambda^{-1}y\), \(y^\top C_\lambda^{-1}y\); nested-level weights reduce LIPA to group sums. Closest prior work: Ho & Ané (2014), *Systematic Biology* 63(3):397–408 (phylolm; abstract via search). **Test:** within 10⁻⁸ of phylosignal on both mocks and trees; 50,000 tips with 999 permutations under 10 s.

### 2 · Math (top pick, effort M)

Measurement-error-corrected λ: \(\mathrm{Var}(y)=\sigma^2C_\lambda+\mathrm{diag}(s_i^2)\) with \(s_i\) each program's slope standard error (pooled within cell when unstable); uncorrected λ equals the true λ times the reliability \(\sigma^2d/(\sigma^2d+s^2)\) (card math, Step 2). Gives tree-structured shrunken growth as a by-product. Closest prior work: Ives, Midford & Garland (2007), *Systematic Biology* 56(2):252–270 (abstract via search); no budget application found. **Test:** corrected λ within 0.15 of noise-free λ on both mocks (gaps 0.70, 0.34 now); ≤ 0.10 on years-shuffled mocks; shrunken 2025 levels beat ebnm's RMSE (0.108, 0.109).

### 3 · New use on our data (effort S)

Tree-borrowed growth for Q2.1: BLUP under \(C_{\hat\lambda}\) vs ebnm's flat segment × function prior. Closest prior work: ebnm (11-13 edition). **Test:** 2025 log-level RMSE ≥ 5% below ebnm on both mocks, and no worse for programs alone in their cell; null with shuffled tips.

**Why Math is the top pick.** The largest finding is that noise hides half or more of the hierarchy's signal; a measurement-error model turns that into a per-program "real change vs noise" answer (Q2.3) and feeds the borrowing avenue.

---

## Liang–Kleeman information flow (LKIF)

Liang, X. S. (2014), "Unraveling the cause-effect relation between time series", *Physical Review E* 90:052150; Liang, X. S. (2021), "Normalized multivariate time series causality analysis and causal graph reconstruction", *Entropy* 23(6):679; LK_Info_flow 3.1.2.1 (PyPI; GitHub YinengRong/LKIF). Scouted on the [2026-11-20 scheduled edition](2026-11-20.html#lkif), aimed at [Q1](QUESTIONS.md#q1) (Q1.1, Q1.3, Q1.5), public aggregates. Novelty: exotic-transfer (climate dynamics). Home-field verdict: contested. Status: proposed (interesting). Issue [#82](https://github.com/jgridifier/research-lab/issues/82). Research card: [m/lkif.html](m/lkif.html). Plans only.

**Found via.** Web search 2026-11-20 14:21 ET → [LK-Info-Flow on PyPI](https://pypi.org/project/LK-Info-Flow/), [YinengRong/LKIF](https://github.com/YinengRong/LKIF); robustness reading: Liang 2021 (PMC8228659), arXiv:1503.08389, Docquier et al. 2024 (NPG 31:115), a 2023 Measurement paper (abstract only), arXiv:2104.00718 (abstract). Field: climate / atmosphere–ocean dynamics.

**What our run showed.** Liang (2021) network reproduced within 0.4 pp (all 7 edges every run; the 90% rule adds 3.2 spurious edges of 23). Weekly repo graph (399 weeks): spread → fails τ +1.7% (bootstrap p 0.033), spread → DVP volume τ −3.6% (p 0.013), none Holm-significant; fails → spread none. Leveraged positioning → fails is Granger-significant (p 0.012) with no flow (τ −0.10%, p 0.26). The package test equals the lag-1 Granger t and is oversized 14–20% on our data (shift surrogates 39–67%). Monthly Form PF: no flow. Miss: LKIF parents do not help a walk-forward ARDL (−2.4% RMSE, DM p 0.57).

### 1 · Engineering (effort M)

A calibrated LKIF engine (NumPy, then Rust) with LK_Info_flow as oracle: centered standard errors, NumPy 2, and the edge-zeroed block bootstrap batched across all \(d(d-1)\) edges from one QR factorization (\(O(B d^2 n)\) instead of \(O(B d^4 n)\)). Closest prior work: LK_Info_flow; Climdyn/Liang_Index_climdyn; v-TimeLKFlow. **Test:** point estimates within 10⁻¹²; corrected asymptotic size in [0.03, 0.07] on the Liang network with zero and nonzero means (300 runs); 999 bootstraps for \(d=30\), \(n=3{,}000\) under 60 s.

### 2 · Math (top pick, effort M)

Sandwich inference for \(\widehat T=\hat a_{ij}C_{ij}/C_{ii}\) and τ: stack VAR and covariance moments into one GMM system with Newey–West long-run covariance, and apply the delta method with \(\nabla g=(C_{ij}/C_{ii},\ \hat a_{ij}/C_{ii},\ -\hat a_{ij}C_{ij}/C_{ii}^2)\); bootstrap only near \(Z_i\) kinks. Closest prior work: Liang (2014/2021) Fisher-information errors; Docquier et al. (2024) i.i.d. bootstrap; Newey & West (1987). **Test:** size in [0.03, 0.07] on all four L3 edges (400 simulations each) and power within 0.05 of the bootstrap at the observed spread → fails effect.

### 3 · New use on our data (effort S)

Storm-window flows for Q1.2: τ on the 13 pre-registered fails storms (11-18) vs quiet weeks, with storm labels moved as circular-shift blocks (999). **Test:** \(|\Delta\tau|\ge0.02\) with Holm p < 0.05 over the two directions; otherwise "no stress-specific flow".

**Why Math is the top pick.** The run's main lesson is that the published test is the Granger test and is oversized on our data; a right-sized analytic test is what makes rolling and storm-window flows usable.

---

## Necessary Condition Analysis (NCA ceilings)

Dul, J. (2016), "Necessary Condition Analysis (NCA): Logic and methodology of 'necessary but not sufficient' causality", *Organizational Research Methods* 19(1):10–52; Dul, J., van der Laan, E. & Kuik, R. (2020), "A statistical significance test for Necessary Condition Analysis", *Organizational Research Methods* 23(2):385–395; NCA 5.1.0 (CRAN). Scouted on the [2026-11-20 scheduled edition](2026-11-20.html#nca-ceiling), aimed at [Q3](QUESTIONS.md#q3) (Q3.1, Q3.2, Q3.3, Q3.5), public data. Novelty: exotic-transfer (organization science; agronomy boundary lines). Home-field verdict: contested. Status: proposed (interesting). Issue [#83](https://github.com/jgridifier/research-lab/issues/83). Research card: [m/nca-ceiling.html](m/nca-ceiling.html). Plans only.

**Found via.** Web search 2026-11-20 14:21 ET → [Dul et al. 2020](https://journals.sagepub.com/doi/10.1177/1094428118795272) and critique links; NCA quick start guide (14:30 ET). Field: organization science.

**What our run showed.** `nca.example` reproduced (d exact; p within Monte Carlo error); port matches R NCA on d. On 360 firm-years: the stressed minimum CET1 ratio caps payout/RWA beyond its correlation (d 0.245 vs spuriousness 95th pct 0.211, p 0.012; within-year p 0.0002), also next-year payout, dividends and buybacks (buybacks: Spearman 0.02, OLS R² 0.04). The drawdown passes the standard test (p 0.010) but its ceiling is correlation-made (p 0.48); pre-tax income sets no ceiling. The trough binds for 69% of firm-years (2013–2025), the SCB for 1.5% (no ceiling beyond chance, within-year p 0.47). The gate tightened after 2020 (d 0.31 → 0.36). Default NCA test calls correlated-only data necessary 56–74% of the time at ρ 0.3. Misses: total payout fragile to the top-2% CET1 trim (p 0.082); envelope looser than a 95% quantile line (headroom 2.04 vs 1.42 pp).

### 1 · Engineering (effort S)

Batched CE-FDH (cumulative max over a \(B\times n\) permutation matrix) with within-group permutations and the Gaussian-copula spuriousness null in one call; R NCA as oracle. **Test:** d within 10⁻¹⁰ of R NCA on `nca.example` and our 4 conditions; 10,000 permutations × 4 conditions under 1 s.

### 2 · Math (top pick, effort M)

Noise-robust ceiling: isotonic upper-quantile (q = 0.95) ceiling by pool-adjacent-violators on the check loss, with \(d_q\) and a worst-case spuriousness null over a copula family (Gaussian, Student-t, Clayton/Gumbel) matched to \(\rho_s\) and tail dependence, with year strata and firm blocks. Closest prior work: Sorjonen & Melin range of spuriousness; Milne/Lark boundary-line censored bivariate normal (R BLA). **Test:** false "necessity" ≤ 0.05 on correlated-only simulations with our marginals (ρs 0–0.3); the minimum-CET1 gate keeps p < 0.05 with the top 2% of x and y removed.

### 3 · New use on our data (effort S)

Distance to the firm's own requirement (stressed trough − (4.5% + SCB), 2021–2025) as the condition, separately for dividends and buybacks (Q3.2/Q3.5). **Test:** d above the spuriousness 95th pct with Holm p < 0.05 for at least one channel and binding share ≥ the raw trough's; otherwise "the raw trough is the better gate".

**Why Math is the top pick.** Both of the method's weaknesses showed up on our data (an oversized default test and a max-envelope set by a few firms); fixing them is what turns the trough-gate finding into something defensible.

---

## Interpolated cross-correlation with RSS lag distributions (ICCF; PyCCF)

Peterson, B. M., Wanders, I., Horne, K. et al. (1998), "On uncertainties in cross-correlation lags and the reality of wavelength-dependent continuum lags in active galactic nuclei", *PASP* 110:660 (arXiv:astro-ph/9802103); PyCCF V2.2 (Sun, Grier & Peterson, ASCL 1805.032). Scouted on the [2026-11-22 scheduled edition](2026-11-22.html#iccf-lag), aimed at [Q1](QUESTIONS.md#q1) (Q1.1, Q1.3), public aggregates. Novelty: exotic-transfer (astrostatistics, reverberation mapping). Home-field verdict: established, with caveats. Status: proposed (interesting). Issue [#85](https://github.com/jgridifier/research-lab/issues/85). Research card: [m/iccf-lag.html](m/iccf-lag.html). Plans only.

**Found via.** Web search 2026-11-22 14:19 ET → [PyCCF, ASCL 1805.032](https://www.ascl.net/1805.032); [pyzdcf](https://github.com/LSST-sersag/pyzdcf). Field: astrostatistics.

**What our run showed.** PyCCF ported to Python 3 and to vectorized NumPy (2×10⁻¹³ parity, 10× faster; lag 0 of the shipped output off by 9.7×10⁻⁴ from a duplicate timestamp). Yu et al. (2020) direction reproduced (η 1.21 > 1); on our cadence slightly tight (η 0.90, 68% coverage 0.61). Five pre-registered Form PF × weekly pairs: only PF reverse repo → DVP volume passes Holm under AR(1) and phase nulls (centroid +38.6 d, 68% [+31, +54] d, r 0.92, p 0.001; ZDCF +46 d); every pair's 68% interval excludes 0. Independent series with our persistence: home-field 68% rule 54–60% false lags, Bartlett 75–99%, our AR(1) null 4.7% (P1) and 14% (P5; P5 survives persistence 0.995/0.999). The P5 lead holds in 2018–21 and flips sign in 2022–25. Miss: no gain over ARDL/SARIMAX in walk-forward (−0.24%, DM p 0.47).

### 1 · Engineering (effort S)

Batched ICCF: interpolation as a sparse matrix built once per sampling; RSS draws as masks and null surrogates as extra columns, so all lags × draws × surrogates run in one pass; PyCCF as oracle. Closest prior work: PyCCF (pure Python and Cython), pyPETaL wrapper. **Test:** r(τ) within 10⁻¹² of the PyCCF port on the sample and 50 random pairs; 2,000 RSS + 2,000 null draws for P1 under 2 s; refitted-AR(1) null size in [0.03, 0.07] at P1 persistence (500 simulations).

### 2 · Math (top pick, effort M)

Calibrated lag confidence set: a detection test for \(\max_\tau|r|\) against a bias-corrected persistent null, and a lag set from inverting, at each candidate \(\tau_c\), the simulated distribution of the drop \(r(\hat\tau)-r(\tau_c)\) under the fitted model with lag \(\tau_c\) (sets can be disjoint). Closest prior work: Alexander (2013) PLIKE likelihood interval for the ZDCF peak (arXiv:1302.1508, abstract read); JAVELIN's DRW likelihood (Zu, Kochanek & Peterson 2011, cited, not read). **Test:** 300 planted-lag pairs at P1 and P5 cadence and persistence, 68% and 95% coverage in [0.63, 0.73] and [0.92, 0.97]; false "lag found" ≤ 0.05 on 300 independent pairs at both persistences; report whether P5's set excludes 0.

### 3 · New use on our data (effort S)

Rolling 36-month ICCF of PF reverse repo → DVP volume, stepped monthly, to date the end of the 2018–21 lead (Q1.3). Break = first month after which \(r^*_w\) stays below its AR(1)-null 95% quantile for six consecutive windows; block-shift null (13-week blocks, 999 shifts). **Test:** break reported only with block-shift p < 0.05 and a stable pre-break centroid (IQR ≤ 30 d); otherwise "no datable break".

**Why Math is the top pick.** The run's main lesson is that the home-field interval measures lag precision, not lag existence, and on our persistence it calls lags in noise most of the time; a calibrated set is what makes any Form PF lead/lag claim defensible, including the rolling analysis.

---

## L-moment regional frequency analysis (Hosking–Wallis; lmomRFA)

Hosking, J. R. M. & Wallis, J. R. (1997), *Regional Frequency Analysis: An Approach Based on L-Moments*, Cambridge University Press (cited, not read); lmomRFA 3.8 and lmom 3.3 (CRAN, Hosking). Scouted on the [2026-11-22 scheduled edition](2026-11-22.html#lmom-rfa), aimed at [Q2](QUESTIONS.md#q2) (Q2.1, Q2.2, Q2.3), SYNTHETIC mock ZBB. Novelty: exotic-transfer (hydrology). Home-field verdict: established, with known limits. Status: proposed (interesting). Issue [#86](https://github.com/jgridifier/research-lab/issues/86). Research card: [m/lmom-rfa.html](m/lmom-rfa.html). Plans only.

**Found via.** Web search 2026-11-22 14:19 ET → [lmomRFA regtst help](https://search.r-project.org/CRAN/refmans/lmomRFA/html/regtst.html); robustness via [homtest documentation](https://rdrr.io/cran/homtest/man/HOMTESTS.html) (Viglione et al. 2007). Field: hydrology.

**What our run showed.** Cascades example reproduced exactly against Hosking's Fortran output (D_i, regional L-moments, kappa, GNO/PE3/Wakeby; H1 0.52 vs 0.62 within simulation noise). On the SYNTHETIC books (901 / 1,549 programs, 4–6 years): H1 picks stated function as homogeneous (median −0.09 / −0.05) and rejects discretionary × size (3.56 / 2.34), text clusters and random groupings; ranks mixed regions better than Brown–Forsythe (AUC 0.86 / 0.89 vs 0.81 / 0.85, post hoc), but no power edge at matched size (pre-registered bar failed). q90 RMSE: RFA by function −23% / −26% vs at-site, tied with category pooling; pre-registered regions −11% (bar failed). Discordancy vs planted mislabels: AUC 0.64 (MS-like) and 0.54 (Corning-like), precision 5–6%. Walk-forward FY2025: RFA passes the promising bar (pinball 0.95 / 0.93), pooled OLS/ARDL better.

### 1 · Engineering (effort S)

Vectorized regtst: L-moments as fixed weight matrices per record length; all regions of a scheme simulated together from the kappa quantile function with segment sums for V; Z-DIST from the same draws; lmomRFA as oracle. Closest prior work: lmomRFA, lmom, lmomco, homtest, nsRFA. **Test:** D_i and V within 10⁻¹⁰ of lmomRFA on Cascades and both mocks; H1 within ±0.1 of the 20-seed lmomRFA mean; 1,000 regions × 500 simulations under 10 s.

### 2 · Math (top pick, effort M)

H-guided region search with a year-effect null: greedy agglomeration over the stated-category lattice (function × segment × text cluster), minimizing simulated q90 RMSE subject to \(H_1^{\rm yr}<1\) per region, where \(H_1^{\rm yr}\) simulates homogeneous regions through a Gaussian copula with the fitted between-program year correlation. Closest prior work: Hosking & Wallis region formation by cluster analysis (cited, not read); nsRFA region formation; Lilienthal, Fried & Schumann (2018) copula-bootstrap H (preprint excerpt read). **Test:** on both books, q90 RMSE ≤ 0.95 × category pooling and ≤ 10% of searched regions mixing answer-key σ classes; on 200 simulated books with ρ̄ = 0.3, size of \(H_1^{\rm yr}\ge2\) in [0.03, 0.07].

### 3 · New use on our data (effort S)

Regional growth curves for year-on-year surprises (Q2.3): fit the regional curve to growth ratios (raking factor divided out) within homogeneous regions; flag FY2025 moves beyond the regional 2.5%/97.5% curve. **Test:** AUC for the planted stated-growth / actually-declining programs (6 / 26) ≥ at-site z + 0.03, with flag precision at the 95% curve.

**Why Math is the top pick.** Today H found the right pooling unit but RFA only tied plain category pooling; a search that can merge and split categories under an honest (correlation-aware) H is the one route to beating it, and it addresses the main home-field critique for our data.

---

## Partial information decomposition (Gaussian PID: MMI and Idep)

Williams, P. L. & Beer, R. D. (2010), arXiv:1004.2515 (abstract read); Barrett, A. B. (2015), *Phys. Rev. E* 91:052802 (Sec. 4 read); Kay, J. W. & Ince, R. A. A. (2018), arXiv:1803.02030 (Sec. 2 read); copula estimator Ince et al. (2017), *Hum. Brain Mapp.* 38(3):1541–1573. Implementations: dit 2.4, gpid, gcmi, and a NumPy port in the run folder. Scouted on the [2026-11-23 scheduled edition](2026-11-23.html#gaussian-pid), aimed at [Q3](QUESTIONS.md#q3) (Q3.2, Q3.3, Q3.4, Q3.5), public data. Novelty: exotic-transfer (computational neuroscience / information theory). Home-field verdict: promising but contested. Status: proposed (interesting). Issue [#99](https://github.com/jgridifier/research-lab/issues/99). Research card: [m/gaussian-pid.html](m/gaussian-pid.html). Plans only.

**Found via.** Web search 2026-11-23 14:23 ET → [gpid](https://github.com/praveenv253/gpid) / [arXiv:2307.10515](https://arxiv.org/abs/2307.10515) and [Barrett (2015)](https://arxiv.org/abs/1411.2832); X search 14:40 ET → [post](https://x.com/Encoding/status/2118725778070266240) → [arXiv:2611.08131](https://arxiv.org/abs/2611.08131). Field: computational neuroscience.

**What our run showed.** Home field reproduced: Williams–Beer AND gate (redundancy 0.3113, synergy 0.5) with CCS and I_dep disagreeing (0.104, 0.082); Barrett eqs. (64)–(67) to 10⁻¹⁵; Kay & Ince Example 4 to 4 dp; gcmi parity 2×10⁻¹⁵. On 2021–2025 stress tests (132 firm-years, within-year ranks): SCB 0.023 bits about payout/RWA, drawdown 0.111, both 0.208; MMI synergy 0.097 (firm-bootstrap CI 0.008–0.186; Freedman–Lane p = 0.0002), dividends 0.185; OLS gives the SCB t = +5.07 (VIF 6.5) and commonality a negative common share (−0.236). Post hoc: the synergy is the dividend add-on (SCB − drawdown; Spearman 0.83 with dividends/RWA above the floor; synergy −0.006 when it replaces the SCB). Miss: Idep synergy 0.078 and the Hi-Fi lower bound 0.074 have CIs reaching 0 (Idep power 32% at our shape). Q3.4: Adverse drawdown adds nothing robust. Q3.3: shared information of drawdown and pre-tax income rose 0.036 → 0.128 bits after 2020 (exact p = 0.033). Walk-forward: the redundant source adds ≤ 0.6% RMSE in OLS and ARDL (as PID predicts); nothing beats climatology by much.

### 1 · Engineering (effort S)

A batched Gaussian-copula PID engine: MMI, Idep and the Hi-Fi–MMI segment from three copula correlations; Freedman–Lane permutations as one gather plus two matrix–vector products (only the weak column changes); firm-block bootstrap from cached per-year rank tables; all pairwise PIDs for p features from one correlation matrix; pass/warn/fail judgement. Closest prior work: gpid (no resampling nulls), gcmi (MI only), dit (discrete), JIDT (Java). **Test:** atoms within 10⁻¹⁰ of the closed forms and this run's port on P1–P3; Kay & Ince Example 4 to 4 dp; ≥ 50× faster than this run's 6.6 s per pair (4,999 + 4,999 permutations, 2,000 bootstraps).

### 2 · Math (top pick, effort M)

Measure-robust synergy with a named contrast: (i) report \(S\in[\max(0,-\mathrm{coI}),S_{\rm MMI}]\) with a joint firm-block bootstrap, calling synergy robust only if the lower end's one-sided 95% bound is above 0 after per-atom Cai et al. bias correction; (ii) Freedman–Lane within-year null at the lower end; (iii) since \(S_{\rm MMI}=I(T;X_w\mid X_s)\), report the carrying contrast \(d=X_w-bX_s\) in source units with a bootstrap band, and its angle to rule-based contrasts. Closest prior work: Van Santen, Rosseel & Marinazzo (2026, arXiv:2611.08131; segment, no inference); Venkatesh et al. (2023; union-information bias correction); Kay & Ince (2018; deviance tests). **Test:** Gaussian simulations at n = 132 (300 per setting): robust-synergy false-positive rate ≤ 5% at true synergy 0 and power ≥ 60% at 0.08 bits; on P1 the contrast is within 15° of SCB − drawdown. Null: Freedman–Lane within year.

### 3 · New use on our data (effort M)

Text vs numbers for many short programs (Q2.2, SYNTHETIC mocks): target program growth; sources TF-IDF SVD components of the scrubbed descriptions vs tabular features; multivariate Gaussian-copula PID (~G-PID for vector sources, MMI and Idep as bounds). **Test:** unique(text) CI excludes 0 on the generator's planted text-signal programs and ≤ 0.01 bits with the cue scrubbed; within-function text permutation null (999).

**Why Math is the top pick.** Today's headline (SCB × drawdown synergy) holds only at the MMI end of the range of PID measures; making synergy measure-robust and naming its contrast is what turns PID from a suggestive picture into a claim we can defend, and it would have found the dividend add-on without a post-hoc step.

---

## Phase slope index (PSI; EEG effective connectivity)

Nolte, G., Ziehe, A., Nikulin, V. V., Schlögl, A., Krämer, N., Brismar, T. & Müller, K.-R. (2008), *Phys. Rev. Lett.* 100:234101, arXiv:0712.2352 (abstract and definition read); Haufe, S., Nikulin, V. V., Müller, K.-R. & Nolte, G. (2013), *NeuroImage* (abstract read). Aimed at Q1. Home-field verdict: well established as a linear lead-lag measure; contested as causal direction.

**Found via.** Web search 2026-11-24 ~2:35 PM ET → [arXiv:0712.2352](https://arxiv.org/abs/0712.2352); critique search ~2:40 PM ET → [Haufe et al. 2013](https://pubmed.ncbi.nlm.nih.gov/23006806/).

**What our run showed.** On public weekly and monthly funding series no pair has a significant PSI after Holm; the standard Granger test flags two pairs and false-alarms 13.4% on matched-persistence independent weekly fails × DVP pairs against PSI's 0.6%. PSI's jackknife test is itself over-cautious at 6–15 segments (size 0.6–4.1%). Vectorised PSI is 6.1× faster than a per-pair loop; parity with mne-connectivity was not reached. See [2026-11-24](2026-11-24.html).

### 1 · Engineering (effort S)

psi-fast: segment cross-spectra sums kept once, each leave-one-out PSI by subtraction (cost \(O(PKF)\) not \(O(PK^2F)\)); trace and match mne-connectivity's coherency estimator. Closest prior work: mne-connectivity `phase_slope_index` (v0.9.0, source read); no batched jackknife found. **Test:** Ψ within 1e-8 of mne on 20 pairs; 1,000 pairs in under 1 s on 4 vCPU.

### 2 · Math (top pick, effort M)

A small-sample-calibrated PSI test: delta-method variance from the complex-Wishart cross-spectrum (t reference, K − 1 df) or a time-reversal surrogate null. Closest prior work: Nolte et al. (2008) jackknife; Haufe et al. (2013) time-reversed surrogates for Granger measures; no small-K calibration study of the PSI jackknife found in the sources read. **Test:** size in [0.03, 0.07] at K = 11–15 on the matched-persistence simulations (independent and shared shock); power ≥ 0.80 for a planted 2-week (weekly) or 2-month (monthly) delay.

**Why Math is the top pick.** Today's headline null is only as strong as the test, and the test's size is 0.6–4.1%.

### 3 · New use on our data (effort M)

Band-by-regime lead-lag map of the funding stack (Q1.3): three bands, pre-registered stress and calm regimes, calibrated SEs, Holm over pairs × bands × regimes; extend to CFTC TFF and FINRA margin once refreshed. Closest prior work: LKIF (11-20) and ICCF (11-22) on the same series; none found for PSI on market data. **Test:** at least one cell survives Holm and repeats its sign in a held-out half; null cells passing ≤ 5%.

## Extreme deconvolution (XD; astrostatistics)

Bovy, J., Hogg, D. W. & Roweis, S. T. (2011), *Annals of Applied Statistics* 5(2B):1657-1677, arXiv:0905.2979 (abstract and body read). Aimed at Q2 (Q2.3 real change vs noise; Q2.4 structure). Home-field verdict: well established in astronomy; thin outside it. SYNTHETIC mock books only.

**Found via.** Web search 2026-11-25 for the astrostatistics paper while hunting Q2 real-change-vs-noise methods in adjacent fields → [arXiv:0905.2979](https://arxiv.org/abs/0905.2979) and [jobovy/extreme-deconvolution](https://github.com/jobovy/extreme-deconvolution).

**What our run showed.** XD reads the noise share of program-growth spread at 0.835 (answer key 0.894, Corning mock, seed 20261113) where a Gaussian mixture reports 0.006, and denoises each program's last-year change to RMSE 0.062 against 0.071 for ebnm and 0.203 raw (6.8 to 15.8% below ebnm on all four runs). It did not find the planted clusters (best-F1 ahead of the mixture by 0.05 in 0 of 7 groups) and it is no better than no-change or ARDL as a forecaster. Our NumPy port matches Bovy's C to 3e-12 and runs 2.8x faster at n = 1,800.

### 1 · Engineering (effort S)

xd-fast: batched EM with a symmetrised M-step (round-off asymmetry grew about 1.4x per iteration in our second port), restarts and BIC in one call, posterior means and intervals; Bovy's C as the oracle. Closest prior work: Ritchie & Murray (2019), scalable minibatch XD on GPUs (arXiv:1911.11663, abstract read); astroML `XDGMM` (40.4 s at n = 1,800 in our run). **Test:** parameters within 1e-10 of the C code on 20 seeds; at least 3x faster than the C code at n = 100,000, K = 6, D = 5, 200 iterations on 4 vCPU; a symmetrisation-off run must fail parity.

### 2 · Math (top pick, effort M)

XD with estimated noise: \(S_i=\lambda_i^{-1}S_i^0\), \(\lambda_i\sim\Gamma(k_i/2,k_i\hat\sigma_i^2/2)\) from \(k_i\) budget-actual gaps, giving a scale-mixture E-step weight \(E[\lambda_i\mid x_i,j]\). Closest prior work: Staudenmayer, Ruppert & Buonaccorsi (2008), *JASA* 103:726-736 (title in Bovy et al.'s reference list, not read); Cowan (2019), *Eur. Phys. J. C* (snippet only); no XD with a scale mixture on estimated noise found in the sources read. **Test:** with \(\hat\sigma_i\) rebuilt from k = 2 to 6 simulated gaps, 90% intervals for denoised changes cover in [0.88, 0.92] and are at least 0.03 closer to 0.90 than plain XD; null: \(\hat\sigma_i\) permuted across programs loses the advantage.

**Why Math is the top pick.** Every XD result depends on the known-noise assumption, and real budget-actual gaps would give two to six values per program, not the good \(\hat\sigma_i\) the mocks supply.

### 3 · New use on our data (effort M)

Noise-floor ledger for Q2.3: per program, the XD posterior probability that the true change exceeds 5% in absolute value, rolled up by function and segment. Closest prior work: ebnm (our 2026-11-13 card); Soloff, Guntuboyina & Sen (arXiv:2109.03466, abstract read). **Test:** AUC for planted real movers at least 0.02 above ebnm's local false sign rate on both mock books and both seeds; null: years shuffled within program gives AUC within 0.02 of 0.5. Real budgets required before any claim on actual programs.

---

## Compositional data analysis (CoDa; geochemistry)

*2026-11-30 scheduled scout, aimed at Q3 (public data). Grounded in [2026-11-30](2026-11-30.html#coda-compositional); card [m/coda-compositional.html](m/coda-compositional.html); issue [#116](https://github.com/jgridifier/research-lab/issues/116). Home-field verdict: well established (geochemistry), contested on zeros and coordinates. Interesting.*

**Found via.** Web search 2026-11-30 → [Math. Geosciences regression with compositional data](https://link.springer.com/article/10.1007/s11004-020-09895-w); zeros: [arXiv:2605.22181](https://arxiv.org/abs/2605.22181).

### 1 · Engineering (effort S)

**codafast: clean-room NumPy balances, variation arrays and closure nulls.** Pitch: ilr/balances, variation and proportionality arrays, zero-pattern table and batched closure-preserving permutation nulls in one call. Math: all statistics are functions of Σ = Cov(ln X); a batch of B shuffles is one gather and a batched covariance. Why: Q2 has many part-groups and every null is an R loop; the R packages are GPL ≥ 2. Prior work: compositions 2.0-9, zCompositions 1.6.2, robCompositions 2.7.0 (CRAN, checked 2026-11-30); scikit-bio composition not checked. **Test:** match compositions::ilr and variation to 1e-10 on ArcticLake and the Q3 panel; at least 10× faster than an R loop on the 4,999-shuffle null (289 rows). Null: the R loop.

### 2 · Math (top pick, effort M)

**A zero-aware logistic-normal hurdle model with a size-aware closure null.** Pitch: one likelihood for compositions with essential zeros; null permutes share vectors within size-and-pattern strata. Math: Pr(s|z) multinomial logit over zero patterns; ilr_s(x)|s,z ~ N(B_s z, Σ_s); E[x] = Σ_s Pr(s|z) E[x|s,z]. Why: today's hurdle beats ARDL by only 2.5% and the closure null used net-income shares only. Prior work: arXiv:2608.29954 (snippet only) and the zero-model survey arXiv:2605.22181; none found for DFAST/Y-9C. **Test:** walk-forward 2016–2024 dividend-share RMSE ≤ 0.98 × ARDL (today 0.2408 → 0.2360), year-bootstrap 90% CI of the MSE difference excludes 0, better in at least 7 of 9 years (today 6). Null: ARDL(1,0), per-firm SARIMAX(1,0,0)+exog.

### 3 · New use on our data (effort M)

**Stress-loss mix versus payout mix.** Pitch: composition-on-composition regression of payout balances on the DFAST loss-mix balances (PPNR, provisions, losses). Math: ilr(payout)_it = α_t + Γ ilr(loss)_it + ε, summarized by Procrustes or CCA. Why: Q3 so far used one number per side. Prior work: van den Boogaart et al. 2021 (abstract read); none found for stress tests. **Test:** leave-one-year-out R² > 0 and above the 95th percentile of a within-year shuffle of loss-mix rows (4,999). Null: shuffled rows; benchmark ARDL and SARIMAX.

---

## Wavelet synchrony (wsyn; population ecology)

*2026-12-01 scheduled scout, aimed at Q1 (public data). Grounded in [2026-12-01](2026-12-01.html#wsyn-synchrony); card [m/wsyn-synchrony.html](m/wsyn-synchrony.html); issue [#118](https://github.com/jgridifier/research-lab/issues/118). Home-field verdict: well established for describing synchrony; attribution shares promising but thin. Interesting.*

**Found via.** Web search 2026-12-01 about 2:20 PM ET → [wsyn vignette (CRAN)](https://cran.r-project.org/web/packages/wsyn/vignettes/wsynvignette.pdf); [syncexpl help page](https://rdrr.io/cran/wsyn/man/syncexpl.html).

### 1 · Engineering (effort M)

**wsynfast: a vectorised engine for wavelet synchrony, attribution and surrogate tests.** Pitch: wpmf, wmf, coh, wlm/syncexpl and batched surrogates in one library for panels of hundreds of series. Math: one FFT per series times a precomputed Morlet filter bank; batched AAFT (B × N phase draws, one rank remap); the wavelet linear model is a complex least squares per timescale, solved in one batched call. Why: surrogate tests dominate the cost (A3 needed 300 × 199 runs; today's NumPy filter bank is 12× faster than R per wpmf). wsyn is GPL-3 and today's port is a translation (GPL-3), so a permissive library needs a clean-room rewrite from the papers, or Jared picks GPL-3. Prior work: R wsyn 1.0.4; none found as a Python package (one search). **Test:** match R wsyn 1.0.4 to 1e-10 on the vignette example and the fails panel; a 1,000-surrogate drop test on 4 × 618 at least 10× faster than R. Null: R wsyn as oracle.

### 2 · Math (top pick, effort M)

**Calibrated "synchrony explained": an excess-over-null share with a confidence band.** Pitch: report the share a driver explains beyond what a spectrum- and synchrony-matched unrelated driver explains by chance, with a test-inverted interval. Math: Δq = q − median_b q*_b over synchrony-preserving surrogates of the driver (the draws wlmtest already makes). Heuristic to derive: E[q*] is of order p_eff/T_e (overfit of one complex coefficient per timescale), so long timescales and short samples inflate raw shares more than small N does. Why: Form PF "explains" 63% of 12–36-month fails synchrony yet its drop test gives p = 0.12; weekly 9.6% vs 2.7% band shares cannot be compared without calibration. Prior work: Sheppard et al. 2019 (surrogate tests, raw shares); adjusted R² is the regression analogue; none found for wavelet syncexpl. **Test:** known-truth simulation (AR(1) locations, N 4/8/12, T 136/618, true share 0/10/30%): |bias(Δq)| ≤ 2 points in every cell, 90% interval coverage 87–93%, and raw-share bias at a true 0% above 10 points in at least one cell (else not needed). Null: raw syncexpl plus the wlmtest p-value.

### 3 · New use on our data (effort S)

**Time-localised attribution: when does funding stop explaining fails? (Q1.3).** Pitch: a disconnect index D(t, σ) = |Ē|² / |W̄_resp|² from one wavelet-linear-model fit, averaged over pre-listed episodes (Mar–Jun 2020, Mar–May 2023, Aug–Dec 2025). Math: the pointwise identity |W̄|² = |M̄|² + |Ē|² + 2Re(M̄ Ē*); null from synchrony-preserving surrogates of tri-party volume, refit each draw. Why: earlier Q1.3 work (CRQA, CCM, lag tracking) never split "fails synchronised" from "funding explains it". Prior work: Sheppard et al. 2016 compare synchrony and its explanation before and after 1993 (by period, not pointwise); none found for funding markets. **Test:** D in an episode exceeds its surrogate 95th percentile (1,000) in at least 2 of 3 episodes; benchmark the 26-week rolling correlation gap between fails and tri-party. Description only.

## Data-driven SIMCA (DD-SIMCA; chemometrics)

*2026-12-06 scheduled scout, aimed at Q2.2 (SYNTHETIC mock data). Grounded in [2026-12-06](2026-12-06.html#dd-simca); card [m/dd-simca.html](m/dd-simca.html); issue [#120](https://github.com/jgridifier/research-lab/issues/120). Home-field verdict: well established for one-class authentication; method work mostly from one group. Interesting.*

**Found via.** Web search 2026-12-06 about 2:20 PM ET → [svkucheryavski/ddsimca-py](https://github.com/svkucheryavski/ddsimca-py); [ddsimca on PyPI](https://pypi.org/project/ddsimca/).

### 1 · Engineering (effort M)

**A many-label, many-window DD-SIMCA engine with cross-fitted distances.** Pitch: one call fits a class model per stated label and per rolling window, and returns h, q, F, the decision and the dominant distance for every program, each scored by a model that did not see it. Math: labels are batched thin SVDs; held-out distances come from K-fold refits or rank-one downdates of XᵀX; (h0, Nh, q0, Nq) are re-estimated on held-out distances. Why: today's scoring was in-sample, and window flags overlapped only 14–34%; Q2 has dozens of labels and thousands of programs. Prior work: ddsimca 1.1.0 (one model at a time, in-sample) and prcv 1.3.0 (pcvpca, used in the package demo; paper not read); no multi-label engine found (one search). **Test:** parity ≤ 1e-9 with ddsimca on today's 6 cells; 50 labels × 5 windows × 10,000 programs in under 5 s on 4 vCPU; cross-fitted clean false-flag rate within 4–6%. Null: ddsimca in-sample as oracle.

### 2 · Math (top pick, effort M)

**A contamination-robust class model whose α stays honest after trimming.** Pitch: fit each label on its most typical members via C-step refits, then correct the scaled-χ² laws for the trimming. Math: keep the ⌈(1−τ)I⌉ members with the smallest F, refit, iterate; match the first two moments of a χ²(N) truncated at its (1−τ) quantile (E[X | X ≤ c] = N·P_{N+2}(c)/P_N(c)) to get (u0, N); τ from the γ outlier rule. Still to derive: whether Nf = Nh + Nq holds after trimming. Why: stated labels are exactly what is in doubt, so the class contains the mismatches. Classic DD-SIMCA found 6/17 planted vendors and 2/26 planted decliners on the Morgan Stanley mock. One untuned outlier pass found 17/17, without a guaranteed false-flag rate. Prior work: Hubert, Rousseeuw & Vanden Branden (2005), ROBPCA, *Technometrics* 47(1):64–79 (abstract read); ddsimca's robust limits use median and IQR without trimmed refits; no trimming-corrected DD-SIMCA found (one search). **Test:** simulated classes of n = 125/500/1,000 with 0/5/10/20% planted off-pattern members, 500 replications: clean false-flag rate in 3–7% in every cell and recall ≥ 0.8 at 10% contamination where classic is below 0.5; then one confirmatory run on both mocks. Null: classic and robust ddsimca.

### 3 · New use on our data (effort S)

**Relabel suggestions for Q2.2.** Pitch: run every label's model on every program and report "rejected by its stated label, accepted by X", with the reason. Math: d_iℓ = 1[F_iℓ ≤ χ²_{1−α}(N_fℓ)]; suggest the accepting label with the smallest F_iℓ/χ²_{1−α}(N_fℓ); "accepted by none" is its own answer. Why: today's flags say "not people", while Q2.2 asks what the program is instead; the mocks hold the true labels. Prior work: Rodionova, Titova & Pomerantsev (2016), *TrAC* 78:17–22, which cross-applies class models to named alternative classes (read); none found for budget or text labels. **Test:** among flagged programs, agreement of the suggested label with the planted true label ≥ 2× a label-shuffle null (999) on both mocks; "accepted by none" reported separately. Null: shuffled labels.

## Generalized dissimilarity modelling (GDM; community ecology)

*2026-12-07 scheduled scout, aimed at Q1.4 (real public aggregates). Grounded in [2026-12-07](2026-12-07.html#gdm); card [m/gdm.html](m/gdm.html); issue [#122](https://github.com/jgridifier/research-lab/issues/122). Home-field verdict: well established; inference under site-pair dependence is the known weak spot. Interesting.*

**Found via.** Web search 2026-12-07 about 2:20 PM ET → [gdm reference manual](https://search.r-project.org/CRAN/refmans/gdm/html/gdm.html); [gdm on CRAN](https://cran.r-project.org/package=gdm).

### 1 · Engineering (effort M)

**A batched GDM engine with cheap nulls that never silently returns nothing.** Pitch: precompute the pair × I-spline difference design once, so a null draw rebuilds one predictor's block and warm-starts NNLS, and degenerate windows return a labelled zero-turnover fit, not NULL. Math: X has columns |I_pk(x_pi) − I_pk(x_pj)| over n(n−1)/2 pairs; IRLS with an active-set NNLS inner step; only one 3-column block changes per draw; stream pair blocks in Rust/Numba. Why: gdm returned NULL in 14 windows today, and the size study needed 80,000 fits. Closest prior: gdm 1.6.0-7 (one fit per call; gdm.varImp refits per permutation) and bbgdm (Woolley et al. 2017); no batched-null engine found (not a dedicated search). Test (pre-stated): parity ≤ 1e-6 with gdm on southwest and today's panel; 199-draw null at 1,000 sites < 60 s on 4 vCPU; a fit or labelled zero-turnover result on all 14 failing windows. Null: gdm as oracle.

### 2 · Math (top pick, effort M)

**A calibrated time-series null for GDM importance.** Pitch: when sites are consecutive months, replace the tested gradient with surrogates that keep its time-series structure (circular shift of increments, then re-integrate; or IAAFT) and verify size. Math: T_p = DE_full − DE_−p; x*_p = x_p1 + Σ_{s≤t} Δx_p,π_k(s), removing the level wrap jump (sd √(n−1) steps); max-T over gradients for family-wise control. Why: today's reverse-repo result (2.85 points, shift p = 0.005) can't be trusted while the level shift rejects 13% and site permutation 38% on random walks; every distance-based test on monthly data in the lab shares the problem. Closest prior: Martínez-Santalla et al. 2022 (site-block resampling; abstract read), Woolley et al. 2017 (Bayesian bootstrap; abstract read), Schreiber & Schmitz 1996 PRL 77:635–638 (IAAFT; record verified, not read). Test (pre-stated): n = 92, 500 reps per cell, size of the 5% test in [0.02, 0.08] for random-walk and AR(1) φ = 0.9 predictors under both surrogates; power ≥ 0.80 at a planted 2-point effect; then re-test reverse repo once. Null: today's A4 design.

### 3 · New use on our data (effort S)

**Q3: does payout-mix turnover between banks kink at the SCB floor?** Pitch: banks as sites within each stress-test year, payout parts (dividends, net buybacks, retained) as the community, stress drawdown / SA pre-tax income / size as gradients; the 2.5% floor predicts a flat drawdown spline below 2.5 points. Math: Bray–Curtis of parts; within-year pairs only; knot at 2.5; statistic = share of the drawdown spline's rise above 2.5; null: within-year drawdown shuffle (999). Why: the 11-30 balance regressions are linear and found only a weak channel effect (t −1.77). Closest prior: our 11-30 CoDa card; no GDM use on bank payouts found (one search). Test (pre-stated): ≥ 70% of the rise above 2.5 at shuffle p ≤ 0.05, robust to dropping 2020; descriptive only, no Y-9C forecasts.

## Budyko–Fu supply/demand curve (catchment hydrology)

*2026-12-08 scheduled scout, aimed at Q3.1–Q3.3 (real public DFAST + Y-9C). Grounded in [2026-12-08](2026-12-08.html#budyko-fu); card [m/budyko-fu.html](m/budyko-fu.html); issue [#125](https://github.com/jgridifier/research-lab/issues/125). Home-field verdict: contested (envelope long-standing; per-unit ω and along-curve attribution disputed). Interesting. Novelty: exotic-transfer.*

**Found via.** Web search 2026-12-08 about 2:20 PM ET → [tylerbhampton/budykoR](https://github.com/tylerbhampton/budykoR).

### 1 · Engineering (effort S)

**budykofast: Budyko fits, implied ω, the Wang–Hejazi split and both nulls in one vectorized call.** Pitch: Newton/Brent on ω with the analytic ∂F/∂ω, monotone root for implied ω, permutation and circular-shift nulls and a cluster bootstrap built in, dropped points reported. Math: F = 1 + φ − (1 + φ^ω)^(1/ω); ∂F/∂ω = G·[ln(1 + φ^ω)/ω² − φ^ω ln φ /(ω(1 + φ^ω))], G = (1 + φ^ω)^(1/ω). Why: budykoR is grid / nls only, drops y > φ silently and has no nulls. Closest prior: budykoR 1.1.0; hydroTools `budyko_fit`; no library with nulls found (not a dedicated search). Test: |Δω| ≤ 1e-6 vs budykoR; 999-draw nulls on 329 rows < 2 s; implied ω on 1e6 points < 1 s; nulls size 3–7% on 500 no-link panels.

### 2 · Math (top pick, effort M)

**A storage-aware, shrunk Budyko curve for short, noisy bank panels.** Pitch: payouts draw on capital (storage), and each bank has its own policy; add both. Math: P* = NI + κ·S_{t−1} (start-of-year CET1 above requirement), y* = E/P* = F(E0/P*; ω_i) + ε, log(ω_i − 1) ~ N(μ, τ²) by marginal likelihood (Laplace), errors-in-variables on φ; κ = τ = 0 is today's model. Why: today's curve had R² −0.03, so neither the binding question nor the era split can be read off it. Closest prior: Zhang et al. (2008) J. Hydrol. 360:117–131 (variable time-scale Budyko water balance; title from the Berghuijs et al. 2020 reference list, not read); no finance use found. Test: walk-forward 2016–2025 R² > 0 and RMSE ≤ ARDL (0.410) with year-block 90% CI of the MSE difference < 0; above-supply firm-years 14.3% → ≤ 5%; within-year permutation p ≤ 0.05; synthetic ω_i coverage 85–95%. Kill: out-of-sample R² ≤ 0.

### 3 · New use on our data (effort S)

**Q3.3: do banks follow their own Budyko curve from test to test?** Pitch: Reaver et al.'s trajectory test, on banks, before any along-curve attribution is trusted. Math: implied ω_it per bank and test; Spearman ρ of ω_it vs ω_it' over consecutive tests; within-bank share of ω variance; null: within-year bank-label shuffle (999). Why: today's era split (+0.045 along the curve) contradicts OLS (+0.031 era); this decides which is usable. Closest prior: Reaver, Kaplan, Klammler & Jawitz (2022) HESS 26:1507–1525 (abstract read). Test: usable only if ρ ≥ 0.5, shuffle p ≤ 0.05 and within-bank share < 50%; else withdraw the A2 split.

## Double constrained correspondence analysis (dc-CA, douconca; community ecology)

*2026-12-09 scheduled scout, aimed at Q2.2–Q2.4 (SYNTHETIC mock ZBB books). Grounded in [2026-12-09](2026-12-09.html#dc-ca); card [m/dc-ca.html](m/dc-ca.html); issue [#128](https://github.com/jgridifier/research-lab/issues/128). Home-field verdict: well established core (CCA, fourth-corner max test); dc-CA itself promising but thin on independent replication. Interesting. Novelty: exotic-transfer.*

**Found via.** CRAN package page 2026-12-09 about 2:24 PM ET → [douconca](https://cran.r-project.org/package=douconca) (1.2.6.1; 654 downloads in 30 days).

### 1 · Engineering (effort S–M)

**dccafast: dc-CA and the max test as one fast, block-aware NumPy/Numba library.** Pitch: a Python port of the two-step dc-CA plus the fourth-corner max test with exact year enumeration, block (function-level) permutation of features and a vectorised single-feature screen; douconca as oracle. Math: r = x̃ᵀ P z̃; precompute w = x̃ᵀP so B program-level permutations of F features are one (B·F)×m product; all n! ≤ 720 year orderings precomputed; multi-trait axes by two weighted thin SVDs (algorithm 3 of ter Braak et al. 2018). Why: text screening needs thousands of features × ~1,000 permutations at two levels; douconca permutes one model at a time and has no block permutation; today's vectorised code already matches douconca to 1.3e-15 for single features. Closest prior: douconca 1.2.6.1; ade4 `fourthcorner`/`rlq` (Dray & Dufour 2007, JSS 22(4)); weimea (Zelený, GitHub). No Python implementation found (not a dedicated search). Test: eigenvalues within 1e-10 of douconca on Dune and both mocks; identical max-test p for identical permutations; 1,500-term screen × 999 permutations < 10 s on 4 vCPU; 500 random function-level features reject 3–7%.

### 2 · Math (top pick, effort M)

**A persistence-aware year-level null for short, ordered panels.** Pitch: the max test's year side permutes years as exchangeable, which is too lenient for a persistently drifting mix (a trendless 6-step random walk reaches |r| ≥ 0.9 with time 20.1% of the time vs 1.7% for permuted orderings of a line; toys.py). Math: under the site null, draw gradients x* = standardised partial sums of iid shocks (or AR(1) with φ̂ fitted to the CWM series, sieve bootstrap); p*_site = Pr{|r(x*)| ≥ |r_obs|}; p = max(p_species (block-permuted), p*_site). For a random walk corr(S, t) does not shrink with n (Phillips 1986), so p* is the yardstick for trend vs drift. Why: Q2 books have 5–6 persistent years; the 2/n! floor and year exchangeability are today's binding limits. Closest prior: Phillips (1986) J. Econometrics 33:311–340 (abstract read); restricted permutations in permute (cited in the douconca paper). No trait–environment test with a persistent-site null found. Test: on the mock generator with planted random-walk drift in function-level mix and no feature–time link, persistence-aware max test ≤ 7% while the permutation max test > 10% (500 books); power ≥ 0.5 for the planted AI-demand cluster at 6 years. Kill: power < 0.2 at 6 years (then report that 6 years cannot separate trend from drift).

### 3 · New use on our data (effort S)

**Q2.2 "words that move with the money", beyond the labels.** Pitch: every description 1–2-gram as a single feature in a dc-CA conditioned on the labels, block-permuted max test, BH 10%. Math: residualise each term indicator on the label dummies (weights p₊ₖ), r_j = x̃ᵀ P z̃_j^⊥, block permutation by function, all year orderings, max p, BH across terms. Why: today's composite says text adds ×1.005 / ×1.038, but a composite can hide a few strong phrases. Closest prior: ter Braak (2018) J. Veg. Sci. 29:801–811 (parametric max test for many trait tests; abstract read); weimea `test_cwm` p-adjustment (docs read). Test: programs with flagged terms ≥ 50% planted co-moving cluster members (Corning-like); descriptions shuffled within function flag any term in ≤ 10% of 200 runs.

## Citations used (verified)

- ter Braak, C. J. F., Šmilauer, P. & Dray, S. (2018). Algorithms and biplots for double constrained correspondence analysis. *Environmental and Ecological Statistics* 25:171–197. doi:10.1007/s10651-017-0395-x (open access; abstract and sections 1–3 read 2026-12-09).
- ter Braak, C. J. F. & van Rossum, B.-J. (2025). Linking multivariate trait variation to the environment: the advantages of double constrained correspondence analysis with the R package douconca. *Ecological Informatics* 88:103143. doi:10.1016/j.ecoinf.2025.103143 (open PDF read 2026-12-09; section 4.1 reproduced).
- Peres-Neto, P. R., Dray, S. & ter Braak, C. J. F. (2017). Linking trait variation to the environment: critical issues with community-weighted mean correlation resolved by the fourth-corner approach. *Ecography* 40:806–816. doi:10.1111/ecog.02302 (abstract read 2026-12-09).
- ter Braak, C. J. F., Peres-Neto, P. & Dray, S. (2017). A critical issue in model-based inference for studying trait-based community assembly and a solution. *PeerJ* 5:e2885. doi:10.7717/peerj.2885 (abstract and Table 1 read 2026-12-09).
- ter Braak, C. J. F. (2018). Simple parametric tests for trait–environment association. *Journal of Vegetation Science* 29:801–811. doi:10.1111/jvs.12666 (abstract read 2026-12-09).
- Phillips, P. C. B. (1986). Understanding spurious regressions in econometrics. *Journal of Econometrics* 33:311–340. doi:10.1016/0304-4076(86)90001-1 (bibliographic record and abstract read 2026-12-09).

- Reaver, N. G. F., Kaplan, D. A., Klammler, H. & Jawitz, J. W. (2022). Theoretical and empirical evidence against the Budyko catchment trajectory conjecture. *Hydrology and Earth System Sciences* 26:1507–1525. doi:10.5194/hess-26-1507-2022 (abstract, preprint abstract/conclusions and review record read 2026-12-08).
- Wang, D. & Hejazi, M. (2011). Quantifying the relative contribution of the climate and direct human impacts on mean annual streamflow in the contiguous United States. *Water Resources Research* 47. doi:10.1029/2010WR010283 (abstract and section 2.2 read 2026-12-08).
- Berghuijs, W. R., Gnann, S. J. & Woods, R. A. (2020). Unanswered questions on the Budyko framework. *Hydrological Processes* 34(26):5699–5703. doi:10.1002/hyp.13958 (bibliographic record and reference list only).
- budykoR 1.1.0 (Tyler B. Hampton, GitHub tylerbhampton/budykoR); README Fu example reproduced 2026-12-08.
- Ferrier, S., Manion, G., Elith, J. & Richardson, K. (2007). Using generalized dissimilarity modelling to analyse and predict patterns of beta diversity in regional biodiversity assessment. *Diversity and Distributions* 13:252–264. doi:10.1111/j.1472-4642.2007.00341.x (abstract read 2026-12-07).
- Mokany, K., Ware, C., Woolley, S. N. C., Ferrier, S. & Fitzpatrick, M. C. (2022). A working guide to harnessing generalized dissimilarity modelling for biodiversity analysis and conservation assessment. *Global Ecology and Biogeography* 31:802–821. doi:10.1111/geb.13459 (abstract and section 1.1 read 2026-12-07).
- Woolley, S. N. C., Foster, S. D., O'Hara, T. D., Wintle, B. A. & Dunstan, P. K. (2017). Characterising uncertainty in generalised dissimilarity models. *Methods in Ecology and Evolution* 8:985–995. doi:10.1111/2041-210X.12710 (abstract read 2026-12-07).
- White, P. A., Frye, H. A., Slingsby, J. A., Silander, J. A. & Gelfand, A. E. (2023). Generative spatial generalized dissimilarity mixed modelling (spGDMM). *Methods in Ecology and Evolution* 15:214–226. doi:10.1111/2041-210x.14259 (abstract read 2026-12-07).
- Martínez-Santalla, S., Martín-Devasa, R., Gómez-Rodríguez, C., Crujeiras, R. M. & Baselga, A. (2022). Assessing the nonlinear decay of community similarity: permutation and site-block resampling significance tests. *Journal of Biogeography* 49:968–978. doi:10.1111/jbi.14351 (abstract read 2026-12-07).
- Schreiber, T. & Schmitz, A. (1996). Improved surrogate data for nonlinearity tests. *Physical Review Letters* 77:635–638. doi:10.1103/PhysRevLett.77.635 (bibliographic record verified via Crossref 2026-12-07; not read).
- gdm 1.6.0-7 (CRAN, 2025-05-08, GPL ≥ 3), Fitzpatrick et al.; README southwest example reproduced 2026-12-07.

- Rodionova, O. Ye., Oliveri, P. & Pomerantsev, A. L. (2016). Rigorous and compliant approaches to one-class classification. *Chemometrics and Intelligent Laboratory Systems* 159:89–96. doi:10.1016/j.chemolab.2016.10.002 (full text read 2026-12-06).
- Rodionova, O. Ye., Titova, A. V. & Pomerantsev, A. L. (2016). Discriminant analysis is an inappropriate method of authentication. *Trends in Analytical Chemistry* 78:17–22. doi:10.1016/j.trac.2016.01.010 (full text read 2026-12-06).
- Kucheryavskiy, S., Rodionova, O. & Pomerantsev, A. (2024). A comprehensive tutorial on Data-Driven SIMCA: Theory and implementation in web. *Journal of Chemometrics* 38(7). doi:10.1002/cem.3556 (abstract and introduction excerpt; full text not opened).
- Hubert, M., Rousseeuw, P. J. & Vanden Branden, K. (2005). ROBPCA: a new approach to robust principal component analysis. *Technometrics* 47(1):64–79. doi:10.1198/004017004000000563 (abstract read 2026-12-06).
- ddsimca 1.1.0 (PyPI, 2026-06-21, MIT), Kucheryavskiy; demo reproduced 2026-12-06.

- Sheppard, L. W., Bell, J. R., Harrington, R. & Reuman, D. C. (2016). Changes in large-scale climate alter spatial synchrony of aphid pests. *Nature Climate Change* 6:610–613. doi:10.1038/nclimate2881 (abstract re-checked 2026-12-01).
- Sheppard, L. W., Defriez, E. J., Reid, P. C. & Reuman, D. C. (2019). Synchrony is more than its top-down and climatic parts: interacting Moran effects on phytoplankton in British seas. *PLoS Computational Biology* 15(3):e1006744. doi:10.1371/journal.pcbi.1006744 (abstract read via Europe PMC 2026-12-01).
- Walter, J. A. et al. (2017). The geography of spatial synchrony. *Ecology Letters* 20:801–814. doi:10.1111/ele.12782 (open USDA PDF excerpt).
- Castorani, M. C. N. et al. (2022). Disturbance and nutrients synchronise kelp forests across scales through interacting Moran effects. *Ecology Letters*. doi:10.1111/ele.14066 (abstract via PMC9541195 search result).
- wsyn 1.0.4 (CRAN, 2021-06-18, GPL-3), Reuman, Anderson, Walter, Zhao & Sheppard; vignette example reproduced 2026-12-01.
- Bovy, J., Hogg, D. W. & Roweis, S. T. (2011). Extreme deconvolution: inferring complete distribution functions from noisy, heterogeneous and incomplete observations. *Annals of Applied Statistics*, 5(2B):1657-1677.
- Ritchie, J. A. & Murray, I. (2019). Scalable extreme deconvolution. arXiv:1911.11663.
- Melchior, P. & Goulding, A. D. (2018). Filling the gaps: Gaussian mixture models from noisy, truncated or incomplete samples. arXiv:1611.05806 (*Astronomy and Computing* 25:183-194).
- Soloff, J. A., Guntuboyina, A. & Sen, B. Multivariate, heteroscedastic empirical Bayes via nonparametric maximum likelihood. arXiv:2109.03466.
- Donges, J. F., Schleussner, C.-F., Siegmund, J. F. & Donner, R. V. (2016). Event coincidence analysis for quantifying statistical interrelationships between event time series. *European Physical Journal Special Topics*, 225(3):471–487.
- Siegmund, J. F., Siegmund, N. & Donges, J. F. (2016, arXiv preprint). CoinCalc — A new R package for quantifying simultaneities of event series. arXiv:1603.05038.
- Odenweller, A. & Donner, R. V. (2020). Disentangling synchrony from serial dependency in paired-event time series. *Physical Review E*, 101:052213.
- Lavit, C., Escoufier, Y., Sabatier, R. & Traissac, P. (1994). The ACT (STATIS method). *Computational Statistics & Data Analysis*, 18(1):97–119.
- Abdi, H., Williams, L. J., Valentin, D. & Bennani-Dosse, M. (2012). STATIS and DISTATIS: optimum multitable principal component analysis and three way metric multidimensional scaling. *WIREs Computational Statistics*, 4:124–167.
- Smilde, A. K., Kiers, H. A. L., Bijlsma, S., Rubingh, C. M. & van Erk, M. J. (2009). Matrix correlations for high-dimensional data: the modified RV-coefficient. *Bioinformatics*, 25(3):401–405.
- Josse, J., Pagès, J. & Husson, F. (2008). Testing the significance of the RV coefficient. *Computational Statistics & Data Analysis*, 53(1):82–91.

Only papers we located with venue, year, and pages, plus the four method papers already cited on the scout pages. "Found via" links are only those recorded on the 11-10 and 11-11 pages or in the watchlist.

- Baranowski, R., Chen, Y. & Fryzlewicz, P. (2019). Narrowest-over-threshold detection of multiple change points and change-point-like features. *Journal of the Royal Statistical Society: Series B*, 81(3):649–672.
- Hansen, B. E. (2000). Testing for structural change in conditional models. *Journal of Econometrics*, 97(1):93–115.
- Helske, J. (2017). KFAS: Exponential Family State Space Models in R. *Journal of Statistical Software*, 78(10):1–39.
- Holmes, E. E., Ward, E. J. & Wills, K. (2012). MARSS: Multivariate Autoregressive State-space Models for Analyzing Time-series Data. *The R Journal*, 4(1):11–19.
- Hothorn, T., Hornik, K. & Zeileis, A. (2006). Unbiased Recursive Partitioning: A Conditional Inference Framework. *Journal of Computational and Graphical Statistics*, 15(3):651–674.
- Hothorn, T. & Zeileis, A. (2015). partykit: A Modular Toolkit for Recursive Partytioning in R. *Journal of Machine Learning Research*, 16:3905–3909.
- Kirch, C. (2007). Block permutation principles for the change analysis of dependent data. *Journal of Statistical Planning and Inference*, 137:2453–2474.
- Londschien, M., Bühlmann, P. & Kovács, S. (2023). Random Forests for Change Point Detection. *Journal of Machine Learning Research*, 24(216):1–45.
- Meinshausen, N. & Bühlmann, P. (2010). Stability selection. *Journal of the Royal Statistical Society: Series B*, 72(4):417–473.
- Morley, J., Panovska, I. B. & Sinclair, T. M. (2017). Testing Stationarity with Unobserved-Components Models. *Macroeconomic Dynamics*, 21(1):160–182.
- Nyblom, J. & Harvey, A. (2000). Tests of Common Stochastic Trends. *Econometric Theory*, 16(2):176–199.
- Snyder, R. D., Ord, J. K., Koehler, A. B., McLaren, K. R. & Beaumont, A. N. (2017). Forecasting compositional time series: A state space approach. *International Journal of Forecasting*, 33(2):502–512.
- Wang, T. & Samworth, R. J. (2018). High dimensional change point estimation via sparse projection. *Journal of the Royal Statistical Society: Series B*, 80(1):57–83.
- Zeileis, A. (2005). A Unified Approach to Structural Change Tests Based on ML Scores, F Statistics, and OLS Residuals. *Econometric Reviews*, 24(4):445–466.
- Zeileis, A. & Hothorn, T. (2013). A toolbox of permutation tests for structural change. *Statistical Papers*, 54(4):931–954.
- Zeileis, A., Hothorn, T. & Hornik, K. (2008). Model-Based Recursive Partitioning. *Journal of Computational and Graphical Statistics*, 17(2):492–514.

- Leng, S., Ma, H., Kurths, J., Lai, Y.-C., Lin, W., Aihara, K. & Chen, L. (2020). Partial cross mapping eliminates indirect causal influences. *Nature Communications*, 11:2632.
- Sugihara, G., May, R., Ye, H., Hsieh, C., Deyle, E., Fogarty, M. & Munch, S. (2012). Detecting causality in complex ecosystems. *Science*, 338:496–500.
- Ye, H., Deyle, E. R., Gilarranz, L. J. & Sugihara, G. (2015). Distinguishing time-delayed causal interactions using convergent cross mapping. *Scientific Reports*, 5:14750.
- Bellanger, L. & Husi, P. (2012). Statistical tool for dating and interpreting archaeological contexts using pottery. *Journal of Archaeological Science*, 39(4):777–790.
- Porčić, M. (2013). The goodness of fit and statistical significance of seriation solutions. *Journal of Archaeological Science*, 40(12):4552–4559.
- Lipo, C. P., Madsen, M. E. & Dunnell, R. C. (2015). A theoretically-sufficient and computationally-practical technique for deterministic frequency seriation. *PLOS ONE*, 10(4):e0124942.
- Anderson, S. C., Cooper, A. B. & Dulvy, N. K. (2013). Ecological prophets: quantifying metapopulation portfolio effects. *Methods in Ecology and Evolution*, 4:971–981.
- Cohen, J. E. & Xu, M. (2015). Random sampling of skewed distributions implies Taylor's power law of fluctuation scaling. *PNAS*, 112(25):7749–7754.
- Wang, S. & Loreau, M. (2014). Ecosystem stability in space: α, β and γ variability. *Ecology Letters*, 17(8):891–901.
- Thas, O., De Neve, J., Clement, L. & Ottoy, J.-P. (2012). Probabilistic index models. *Journal of the Royal Statistical Society Series B*, 74(4):623–671.
- Amorim, G., Thas, O., Vermeulen, K., Vansteelandt, S. & De Neve, J. (2018). Small sample inference for probabilistic index models. *Computational Statistics & Data Analysis*, 121:137–148.
- Schoch, D. (2018). Centrality without indices: Partial rankings and rank probabilities in networks. *Social Networks*, 54:50–60.
- Keck, F., Rimet, F., Bouchez, A. & Franc, A. (2016). phylosignal: an R package to measure, test, and explore the phylogenetic signal. *Ecology and Evolution*, 6(9):2774–2780.
- Münkemüller, T., Lavergne, S., Bzeznik, B., Dray, S., Jombart, T., Schiffers, K. & Thuiller, W. (2012). How to measure and test phylogenetic signal. *Methods in Ecology and Evolution*.
- Ho, L. S. T. & Ané, C. (2014). A linear-time algorithm for Gaussian and non-Gaussian trait evolution models. *Systematic Biology*, 63(3):397–408.
- Ives, A. R., Midford, P. E. & Garland, T. Jr. (2007). Within-species variation and measurement error in phylogenetic comparative methods. *Systematic Biology*, 56(2):252–270.
- Liang, X. S. (2014). Unraveling the cause-effect relation between time series. *Physical Review E*, 90:052150.
- Liang, X. S. (2021). Normalized multivariate time series causality analysis and causal graph reconstruction. *Entropy*, 23(6):679.
- Docquier, D., Di Capua, G., Donner, R. V., Pires, C. A. L., Simon, A. & Vannitsem, S. (2024). A comparison of two causal methods in the context of climate analyses. *Nonlinear Processes in Geophysics*, 31:115.
- Edinburgh, T., Eglen, S. J. & Ercole, A. (2021). Causality indices for bivariate time series data: a comparative review of performance. *Chaos* (arXiv:2104.00718; abstract read).
- Newey, W. K. & West, K. D. (1987). A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix. *Econometrica*, 55(3):703–708.
- Dul, J. (2016). Necessary Condition Analysis (NCA): Logic and methodology of "necessary but not sufficient" causality. *Organizational Research Methods*, 19(1):10–52.
- Dul, J., van der Laan, E. & Kuik, R. (2020). A statistical significance test for Necessary Condition Analysis. *Organizational Research Methods*, 23(2):385–395.

- Peterson, B. M., Wanders, I., Horne, K., Collier, S., Alexander, T., Kaspi, S. & Maoz, D. (1998). On uncertainties in cross-correlation lags and the reality of wavelength-dependent continuum lags in active galactic nuclei. *PASP*, 110:660. arXiv:astro-ph/9802103.
- Sun, M., Grier, C. J. & Peterson, B. M. (2018). PyCCF: Python Cross Correlation Function for reverberation mapping studies. Astrophysics Source Code Library, ascl:1805.032.
- Yu, Z., Kochanek, C. S., Peterson, B. M. et al. (2020). On reverberation mapping lag uncertainties. *MNRAS*, 491(4):6045. arXiv:1909.03072.
- Li, J., Shen, Y., Grier, C. J. et al. (2019). The Sloan Digital Sky Survey Reverberation Mapping Project: Comparison of lag measurement methods with simulated observations. *ApJ*, 884:119.
- Alexander, T. (2013). Improved AGN light curve analysis with the z-transformed discrete correlation function. arXiv:1302.1508.
- Hosking, J. R. M. & Wallis, J. R. (1997). *Regional Frequency Analysis: An Approach Based on L-Moments*. Cambridge University Press.
- Viglione, A., Laio, F. & Claps, P. (2007). A comparison of homogeneity tests for regional frequency analysis. *Water Resources Research*, 43:W03428. doi:10.1029/2006WR005095.
- Lilienthal, J., Fried, R. & Schumann, A. (2018). Homogeneity testing for skewed and cross-correlated data in regional flood frequency analysis. *Journal of Hydrology*.
- Wiltshire, S. E. (1986). Regional flood frequency analysis I: Homogeneity statistics. *Hydrological Sciences Journal*.
- Williams, P. L. & Beer, R. D. (2010). Nonnegative decomposition of multivariate information. arXiv:1004.2515.
- Barrett, A. B. (2015). Exploration of synergistic and redundant information sharing in static and dynamical Gaussian systems. *Physical Review E*, 91:052802. arXiv:1411.2832.
- Kay, J. W. & Ince, R. A. A. (2018). Exact partial information decompositions for Gaussian systems based on dependency constraints. arXiv:1803.02030.
- James, R. G., Emenheiser, J. & Crutchfield, J. P. (2017). Unique information via dependency constraints. arXiv:1709.06653.
- Ince, R. A. A., Giordano, B. L., Kayser, C., Rousselet, G. A., Gross, J. & Schyns, P. G. (2017). A statistical framework for neuroimaging data analysis based on mutual information estimated via a gaussian copula. *Human Brain Mapping*, 38(3):1541–1573.
- Venkatesh, P. et al. (2023). Gaussian partial information decomposition: bias correction and application to high-dimensional data. NeurIPS 2023. arXiv:2307.10515.
- Van Santen, N., Rosseel, Y. & Marinazzo, D. (2026). Between Hi-Fi and MMI: the overlap of redundancy and synergy in partial information decomposition. arXiv:2611.08131.
- 12 CFR 225.8(f)(2), stress capital buffer requirement calculation (Federal Reserve FRRS).

## What this is not

Plans only. Nothing here is being built. Edition 3’s plans are grounded in the 11-12 scheduled scout runs already published on that edition’s page; no further fits were run to write these plans. Edition 4’s plans (ebnm, DenseLines) are grounded in the 2026-11-13 scheduled run on SYNTHETIC mock ZBB data. Edition 5’s plans (CRQA, IDR) are grounded in the 2026-11-14 scheduled run, completed 2026-11-15, on public data. Edition 6’s plans (CCM, kairos/tabula) are grounded in the 2026-11-15 scheduled run on public data. Nothing is promoted into analysis-skills. No `APPROVAL.md` is written. No raw private Drive rows are published. This file and its page live in research-lab, not in traceot. Research-lab PRs #25 and #21 are not touched.

- Baselga, A. & Orme, C. D. L. (2012). betapart: an R package for the study of beta diversity. *Methods in Ecology and Evolution*, 3(5):808–812.
- Collins, S. L., Micheli, F. & Hartt, L. (2000). A method to determine rates and patterns of variability in ecological communities. *Oikos*, 91(2):285–293.
- Collins, S. L., Suding, K. N., Cleland, E. E., Batty, M., Pennings, S. C., Gross, K. L., Grace, J. B., Gough, L., Fargione, J. E. & Clark, C. M. (2008). Rank clocks and plant community dynamics. *Ecology*, 89(12):3534–3541.
- Hallett, L. M., Hsu, J. S., Cleland, E. E., Collins, S. L., Dickson, T. L., Farrer, E. C., Gherardi, L., Gross, K. L., Hobbs, R. J., Turnbull, L. & Suding, K. N. (2014). Biotic mechanisms of community stability shift along a precipitation gradient. *Ecology*, 95(6):1693–1700.
- Hallett, L. M., Jones, S. K., MacDonald, A. A. M., Jones, M. B., Flynn, D. F. B., Ripplinger, J., Slaughter, P., Gries, C. & Collins, S. L. (2016). codyn: An r package of community dynamics metrics. *Methods in Ecology and Evolution*, 7(10):1146–1151.
- Lovell, D. R., Pawlowsky-Glahn, V., Egozcue, J. J., Marguerat, S. & Bähler, J. (2015). Proportionality: A Valid Alternative to Correlation for Relative Data. *PLoS Computational Biology*, 11(3):e1004075.
- Malherbe, C. & Vayatis, N. (2017). Global optimization of Lipschitz functions. *Proceedings of the 34th International Conference on Machine Learning*, PMLR 70:2314–2323.
- Quinn, T. P., Richardson, M. F., Lovell, D. R. & Crowley, T. M. (2017). propr: An R-package for Identifying Proportionally Abundant Features Using Compositional Data Analysis. *Scientific Reports*, 7:16520.
- Schluter, D. (1984). A Variance Test for Detecting Species Associations, with Some Example Applications. *Ecology*, 65(3):998–1005.
- De Cáceres, M., Coll, L., Legendre, P., Allen, R. B., Wiser, S. K., Fortin, M.-J., Condit, R. & Hubbell, S. (2019). Trajectory analysis in community ecology. *Ecological Monographs*, 89:e01350.
- Djeghri, N., Sturbois, A., Hélaouët, P., Geissmann, Q., Rimmelin-Maury, P., Boyé, A., Gauthier, O. & De Cáceres, M. (2026). Going round in cycles but going somewhere: Deciphering cyclical dynamics using Ecological Trajectory Analysis. *Ecological Monographs*, 96(2):e70058.
- Pavía, J. M. & Romero, R. (2024). Improving estimates accuracy of voter transitions. Two new algorithms for ecological inference based on linear programming. *Sociological Methods & Research*, 53(3):1491–1533.
- Romero, R., Pavía, J. M., Martín, J. & Romero, G. (2020). Assessing uncertainty of voter transitions estimated from aggregated data. Application to the 2017 French presidential election. *Journal of Applied Statistics*, 47:2711–2736.
- Sturbois, A., De Cáceres, M., Sánchez-Pinillos, M., Schaal, G., Gauthier, O., Le Mao, P., Ponsero, A. & Desroy, N. (2021). Extending community trajectory analysis: New metrics and representation. *Ecological Modelling*, 440:109400.
- Ignatiadis, N. & Wager, S. Covariate-Powered Empirical Bayes Estimation. arXiv:1906.01611.
- Moritz, D. & Fisher, D. (2018). Visualizing a Million Time Series with the Density Line Chart. arXiv:1808.06019.
- Narasimhan, B. & Efron, B. (2020). deconvolveR: A G-Modeling Program for Deconvolution and Empirical Bayes Estimation. *Journal of Statistical Software*, 94(11):1–20.
- Stephens, M. (2017). False discovery rates: a new deal. *Biostatistics*, 18(2):275–294.
- Swihart, B. J., Caffo, B., James, B. D., Strand, M., Schwartz, B. S. & Punjabi, N. M. (2010). Lasagna plots: a saucy alternative to spaghetti plots. *Epidemiology*, 21(5):621–625.
- Nolte, G., Ziehe, A., Nikulin, V. V., Schlögl, A., Krämer, N., Brismar, T. & Müller, K.-R. (2008). Robustly estimating the flow direction of information in complex physical systems. *Physical Review Letters*, 100:234101.
- Haufe, S., Nikulin, V. V., Müller, K.-R. & Nolte, G. (2013). A critical assessment of connectivity measures for EEG data: a simulation study. *NeuroImage* (2013), PubMed 23006806.
- Wang, W. & Stephens, M. (2021). Empirical Bayes Matrix Factorization. *Journal of Machine Learning Research*, 22(120):1–40.
- Willwerscheid, J., Carbonetto, P. & Stephens, M. (2025). ebnm: An R Package for Solving the Empirical Bayes Normal Means Problem Using a Variety of Prior Families. *Journal of Statistical Software*, 114(3):1–33.
- Coco, M. I. & Dale, R. (2014). Cross-recurrence quantification analysis of categorical and continuous time series: an R package. *Frontiers in Psychology*, 5:510.
- Coco, M. I., Mønster, D., Leonardi, G., Dale, R. & Wallot, S. (2021). Unidimensional and Multidimensional Methods for Recurrence Quantification Analysis with crqa. *The R Journal*, 13(1):112–130.
- Henzi, A., Ziegel, J. F. & Gneiting, T. (2021). Isotonic distributional regression. *Journal of the Royal Statistical Society Series B*, 83(5):963–993.
- Henzi, A., Kleger, G.-R. & Ziegel, J. F. (2023). Distributional (single) index models. *Journal of the American Statistical Association*, 118(541):489–503.
- Balabdaoui, F., Henzi, A. & Looser, L. Estimation and convergence rates in the distributional single index model. arXiv:2310.13973.
- Walz, E.-M., Henzi, A., Ziegel, J. & Gneiting, T. (2024). Easy Uncertainty Quantification (EasyUQ): Generating Predictive Distributions from Single-Valued Model Output. *SIAM Review*, 66(1):91–122.
- Ernst, J., Nau, G. J. & Bar-Joseph, Z. (2005). Clustering short time series gene expression data. *Bioinformatics*, 21(Suppl. 1):i159–i168.
- Ernst, J. & Bar-Joseph, Z. (2006). STEM: a tool for the analysis of short time series gene expression data. *BMC Bioinformatics*, 7:191.
- Lloyd, C. E. M., Freer, J. E., Johnes, P. J. & Collins, A. L. (2016). Technical Note: Testing an improved index for analysing storm discharge–concentration hysteresis. *Hydrology and Earth System Sciences*, 20:625–632.
- Vaughan, M. C. H. et al. (2017). High-frequency dissolved organic carbon and nitrate measurements reveal differences in storm hysteresis and loading in relation to land cover and seasonality. *Water Resources Research*, 53. doi:10.1002/2017WR020491.
- Aitchison, J. (1982). The statistical analysis of compositional data. *Journal of the Royal Statistical Society Series B*, 44(2):139–177. doi:10.1111/j.2517-6161.1982.tb01195.x (Crossref record checked 2026-11-30).
- Egozcue, J. J., Pawlowsky-Glahn, V., Mateu-Figueras, G. & Barceló-Vidal, C. (2003). Isometric logratio transformations for compositional data analysis. *Mathematical Geology*, 35:279–300. doi:10.1023/A:1023818214614 (record checked).
- Martín-Fernández, J. A., Barceló-Vidal, C. & Pawlowsky-Glahn, V. (2003). Dealing with zeros and missing values in compositional data sets using nonparametric imputation. *Mathematical Geology*, 35:253–278. doi:10.1023/A:1023866030544 (record checked).
- Palarea-Albaladejo, J. & Martín-Fernández, J. A. (2015). zCompositions: R package for multivariate imputation of left-censored data under a compositional approach. *Chemometrics and Intelligent Laboratory Systems*, 143:85–96. doi:10.1016/j.chemolab.2015.02.019 (record checked).
- van den Boogaart, K. G., Filzmoser, P., Hron, K., Templ, M. & Tolosana-Delgado, R. (2021). Classical and robust regression analysis with compositional data. *Mathematical Geosciences*. doi:10.1007/s11004-020-09895-w (abstract read).
- Greenacre, M. (2024). The chiPower transformation: a valid alternative to logratio transformations in compositional data analysis. *Advances in Data Analysis and Classification*. doi:10.1007/s11634-024-00600-x (abstract read).
