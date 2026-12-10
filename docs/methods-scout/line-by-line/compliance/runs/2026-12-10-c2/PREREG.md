# PREREG: C2 "Does clause A support hypothesis B?" Statistics that augment an LLM judge
Registered 2026-12-10, before any C2 result was computed. Author: Quant · QR, for Jared. Research only.
(Inspected beforehand: dataset shape counts only — 423/61/123 NDAs in train/dev/test, 17 fixed hypotheses, test labels 968 Entailment / 903 NotMentioned / 220 Contradiction; plus one smoke-test LLM call on one **train** NDA to check the output format.)

## Question
An LLM can read a contract and say, hypothesis by hypothesis, "entailed / contradicted / not mentioned". Can a transparent statistics layer around that judge (fusing it with cheaper judges, calibrating it, giving error-controlled answer sets and abstentions, and turning a small human audit into a valid interval) beat the LLM alone and give guarantees the LLM alone cannot?

## Data (public, CC BY 4.0)
ContractNLI (Koreeda & Manning, Findings of EMNLP 2021), https://stanfordnlp.github.io/contract-nli/. 17 hypotheses × NDA, labels Entailment (E) / Contradiction (C) / NotMentioned (N), with evidence spans. Official splits are used as-is:
- **train** (423 docs): only for the hypothesis prior, retrieval/rule thresholds and the NLI aggregation threshold (NLI on a fixed random 60-doc train subsample, seed 20261210, for cost).
- **dev** (61 docs, 1,037 pairs): the *labelled calibration set* for everything in the statistics layer (Bayesian Dawid–Skene confusion priors, temperature/isotonic calibration, conformal threshold, abstention threshold).
- **test** (123 docs, 2,091 pairs): evaluation only. Never used for fitting anything except unsupervised Dawid–Skene EM, which sees no labels.
Gold evidence spans are **never** given to any judge (only used for a retrieval diagnostic).

## Judges
- **J1 LLM:** `codex exec` (headless Codex CLI; model reported by the CLI and logged per call), read-only sandbox, no tools. One call per NDA with all 17 hypotheses; asked for JSON probabilities over {E, C, N} (prompt in `code/llm_judge.py`). Temperature is not settable through the CLI; we log "CLI default". Run on all dev and all test docs (≈184 calls) if wall-clock allows; otherwise a fixed seeded subsample, logged. Token counts are logged per call. A failed/unparseable call is retried once; still-missing pairs fall back to "N" with uniform probabilities and are counted.
- **J2 NLI:** `cross-encoder/nli-deberta-v3-base` (Apache-2.0) on CPU. Retrieval: BM25 (k1 = 1.2, b = 0.75) over the document's official spans, hypothesis as query, top-3 spans. For each span get p(E), p(C); s_E = max p(E), s_C = max p(C). Label E if s_E ≥ t and s_E ≥ s_C, C if s_C ≥ t and s_C > s_E, else N; t from the grid {0.3, …, 0.9} maximising train macro-F1. Probability vector (s_E, s_C, 1 − max(s_E, s_C)) renormalised.
- **J3 Lexical/rule:** BM25 top-span score divided by query length; N if below τ (τ maximises train macro-F1 over train-score deciles); otherwise C if the negation-cue parity (not, no, nothing, neither, nor, without, except, shall not, may not) of the top span differs from the hypothesis, else E.
- **J4 Hypothesis prior:** the train majority label for that hypothesis (ignores the document). Included because it is the "what's usually true" judge that every contract reviewer carries.

## Statistics layer
- **MV** majority vote over J1–J4, ties broken by J1.
- **DS** Dawid & Skene (1979) EM on the discrete labels of J1–J4 over dev ∪ test without labels, initialised from MV, 50 iterations.
- **BDS (primary fused method).** Bayesian Dawid–Skene: per-judge confusion rows θ_j[y, ·] ~ Dirichlet(1 + dev gold counts); class prior per hypothesis π_h ~ Dirichlet(1 + train counts). Posterior mean plug-in: p(y | judges) ∝ π_h(y) Π_j θ̂_j[y, l_j]. Each judge's confusion matrix is published.
- **STACK (secondary, reported, no criteria).** Multinomial logistic regression on dev with features [log J1 probs, J2 probs, one-hot J3, one-hot J4, hypothesis one-hot], C = 1.
- **Calibration.** J1 temperature scaling (fit on dev log-probs). BDS calibrated by top-label isotonic regression fit on dev (BDS-cal). ECE = top-label, 15 equal-width bins, on test.
- **Conformal sets.** Split conformal, LAC score 1 − p̂_y on BDS-cal, fit on dev, α = 0.10. Report test miscoverage, mean set size, % singletons. (Exchangeability is at pair level; pairs within an NDA are dependent, noted as a limitation.)
- **Selective abstention.** Answer only if max p̂ ≥ κ, κ = smallest dev threshold whose dev selective error ≤ 0.05. Report test selective error and answer rate.
- **PPI.** Prediction-powered inference (Angelopoulos, Bates, Fannjiang, Jordan & Zrnic, Science 2023) for θ = share of test pairs that are Entailment ("supported"). Predictor f = BDS-cal p(E). Audit = n test pairs drawn without replacement, n ∈ {50, 100, 200}, 2,000 draws each, 90% normal intervals. θ̂_PP = mean_N f + mean_n (Y − f); classical = mean_n Y (Wald). Truth = the gold share over all N test pairs. PPI++ power tuning (Angelopoulos, Duchi & Zrnic 2023) reported as exploratory.

## Baselines
LLM alone (J1 argmax, raw), MV, NLI alone (J2), lexical alone (J3), prior alone (J4).

## Nulls
- **N1 shuffled documents:** each test hypothesis is judged against a *different* NDA (fixed derangement, seed 7). J2/J3 on all test docs; J1 on a fixed 20-doc test subsample (340 pairs) for cost. BDS (dev-fit, unchanged) is applied.
- **N2 shuffled labels:** dev gold labels are permuted (seed 11) before fitting BDS confusions, calibration and conformal; then evaluated on true test labels.

## Success criteria (all must hold for "pass"; test split; primary = BDS)
- **K1** fused beats LLM: macro-F1(BDS) ≥ macro-F1(J1) + 0.02 **and** the 95% doc-clustered bootstrap (2,000 resamples of NDAs) lower bound of the difference > 0.
- **K2** calibration: ECE(BDS-cal) < ECE(J1 raw) and ECE(BDS-cal) ≤ 0.05.
- **K3** conformal validity: test miscoverage ≤ 0.12 (α = 0.10 + 0.02 tolerance) with mean set size ≤ 1.5.
- **K4** selective validity: test selective error ≤ 0.07 with answer rate ≥ 50%.
- **K5** PPI coverage: empirical coverage of the 90% PPI interval ≥ 0.87 at n = 50, 100 and 200.
- **K6** PPI efficiency: mean width(PPI) ≤ 0.80 × mean width(classical) at n = 100.
- **K7** N1 collapse: BDS macro-F1 on shuffled documents ≤ macro-F1(J4 prior alone) + 0.05 (on the same pairs).
- **K8** N2 collapse: BDS macro-F1 with shuffled dev labels ≤ macro-F1(BDS) − 0.10.

## Exploratory (no thresholds)
Unsupervised DS vs BDS; STACK; J1 temperature-scaled ECE; Mondrian (class-conditional) conformal coverage per label; retrieval recall@3 of gold evidence spans; per-hypothesis error table; LLM tokens and wall-clock.

## Deviations policy
Any post-hoc change is logged in README.md with the original-spec numbers kept.

---

## Amendment A1 (2026-12-10, 3:30 PM ET), before any C2 result was computed
**Why:** Jared changed the brief at 3:24 PM ET: the statistics layer must be **judge-agnostic** (it takes labels or scores from *any* judge — LLM, NLI model, rules or humans — through one interface) and C2 should **not** put a live LLM at the centre. The live LLM judge (J1) is dropped. About 53 headless Codex CLI calls had already run on dev NDAs to collect J1 outputs; they were stopped, are **not used in any result**, and are not committed. Nothing was scored against gold.

**What replaces J1:**
- **Real judges:** J2 NLI, J3 lexical/rule, J4 hypothesis prior, exactly as specified above.
- **Simulated judges (stress test).** Truth = the real ContractNLI gold labels (dev for fitting, test for evaluation), so class balance and per-hypothesis structure are real. A simulated judge j has accuracy a_j (errors spread evenly over the two wrong classes) and emits a label plus a probability vector. Correlation: on each pair, with probability ρ a judge copies a *shared* draw (one draw per pair, shared by all correlated judges, same accuracy); otherwise it draws independently. "Overconfident" judges report p = 0.97 on their label; "honest" judges report their true accuracy. Grid: K ∈ {3, 5} judges; a ∈ {0.6, 0.7, 0.8} (all judges equal) plus a "strong + weak" mix (one 0.85 overconfident "LLM-slot" judge + K−1 judges at 0.65); ρ ∈ {0, 0.3, 0.6}; 100 replicates per cell, seed 20261210.
- Baseline "LLM alone" becomes **best single judge** (by dev macro-F1). On real judges this is NLI, lexical or prior, whichever wins on dev; in simulation it is the strongest simulated judge.

**Amended criteria (replace K1–K8; real = real judges J2–J4 on test; sim = simulation grid on test):**
- **K1 real fusion:** macro-F1(BDS) ≥ macro-F1(best single real judge) + 0.02 and the doc-clustered bootstrap 95% lower bound of the gain > 0.
- **K1s sim fusion:** in the ρ = 0 cells, mean macro-F1 gain of BDS over the best single judge ≥ 0.02 in ≥ 80% of cells. (ρ > 0 cells are reported as the failure-mode map, no threshold; we expect the gain to shrink as ρ rises.)
- **K2 calibration:** real: ECE(BDS-cal) ≤ 0.05 and < ECE(raw NLI probabilities). sim: in the "strong + weak" cells, ECE(BDS-cal) < ECE(raw overconfident strong judge) in all cells.
- **K3 conformal:** real test miscoverage ≤ 0.12 at α = 0.10 with mean set size ≤ 1.5 (set size condition is reported but not required if no judge is strong; see note); sim: mean miscoverage across all cells within [0.08, 0.12].
- **K4 selective:** real test selective error ≤ 0.07 with answer rate ≥ 30%.
- **K5 PPI coverage:** real: 90% PPI coverage ≥ 0.87 at n = 50, 100, 200. sim: ≥ 0.87 in every "strong + weak" cell at n = 100.
- **K6 PPI efficiency:** real: mean width(PPI) ≤ 0.80 × classical at n = 100. (sim widths reported, no threshold.)
- **K7 N1 shuffled documents:** real BDS macro-F1 on shuffled docs ≤ macro-F1(J4 prior alone) + 0.05.
- **K8 N2 shuffled labels:** real BDS macro-F1 with permuted dev labels ≤ macro-F1(BDS) − 0.10.
Note on K3: the set-size bound of 1.5 was registered with a strong LLM judge in mind; without one it is reported only. The answer-rate floor in K4 is lowered from 50% to 30% for the same reason. Both relaxations are made **before** any result.

**Judge-agnostic interface (what the code exposes):** `fuse(judgments, gold=None, prior=None) → posterior, per-judge confusion`, where `judgments` is a table of (item, judge, label[, score]); `calibrate`, `conformal_sets`, `abstain`, and `coverage_interval(pred_scores_all, audit_labels, audit_pred) → PPI interval`. Any judge (an LLM wrapper included) plugs in by emitting rows of that table.
