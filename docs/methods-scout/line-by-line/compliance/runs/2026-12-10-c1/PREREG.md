# PREREG: C1 "Is technique T covered by control C?" Partial/unbalanced OT + calibrated similarity + conformal risk control
Registered 2026-12-10, before any C1 result was computed. Author: Quant · QR, for Jared. Research only.
(The only things inspected beforehand were dataset shape counts: 470 mapped techniques, 109 controls, 5,314 "mitigates" links, 96 non-mappable techniques.)

## Question
Given a requirement-side item (an ATT&CK technique) and a control catalogue (NIST SP 800-53 r5), can transparent text statistics plus optimal transport recover the expert "control C mitigates (covers) technique T" links? Can the predicted coverage sets carry a distribution-free guarantee on missed links?

## Data (all public)
- **Ground truth:** CTID Mappings Explorer, NIST 800-53 r5 ↔ ATT&CK Enterprise 16.1, `status == complete`, `mapping_type == mitigates`. Apache-2.0. https://github.com/center-for-threat-informed-defense/mappings-explorer. The mapping `comments` field is **never** used (leakage).
- **Technique text:** ATT&CK Enterprise 16.1 STIX (`attack-pattern` name + description, citations stripped). https://github.com/mitre-attack/attack-stix-data
- **Control text:** NIST SP 800-53 r5 OSCAL catalog, base controls (title + statement + guidance; enhancements excluded). https://github.com/usnistgov/oscal-content. Control IDs are normalised (AC-2 ↔ AC-02).
- **Universe:** the 109 mapped controls × the techniques with ≥ 1 link and text. The 96 non-mappable techniques are used only in exploratory E1.

## Splits (no leakage)
Techniques are split at random 50/50 into fit/calibration vs test, grouped by parent technique (T1234 and T1234.xxx always go to the same side), for 5 seeds (20261210 + k). Everything learned (TF-IDF vocabulary/IDF, control popularity prior, OT hyperparameters, calibration, conformal threshold) uses the fit side only. The fit side is itself split 50/50 into "train" (prior, hyperparameter grid) and "cal" (calibration + conformal).

## Similarity (shared by all methods)
S_ij = TF-IDF cosine (word 1–2-grams, sublinear tf, English stop words, min_df = 2) between technique i and control j. The vectoriser is fit on control texts + fit-side technique texts only.

## Method M (registered)
1. **Unbalanced entropic OT** (Chizat et al. 2018; Chapel et al. 2020 for the partial/PU view). Cost C = 1 − S. Row marginal a_i = k̄ (mean links per technique on train). Column marginal b_j ∝ (train link count of control j + 1), scaled to total mass k̄·n. KL-relaxed marginals with τ and entropic ε chosen on train from the grid ε ∈ {0.02, 0.05, 0.1}, τ ∈ {0.1, 1, 10}, maximising train AUPRC.
2. **Score** = row-normalised plan P_ij = T_ij / a_i. Calibrated to a probability with isotonic regression on cal.
3. **Coverage set** for technique i: {j : p̂_ij ≥ λ̂}. λ̂ is chosen by **conformal risk control** (Angelopoulos et al. 2022) on cal so that the expected per-technique false-negative rate (missed links / true links) is ≤ α = 0.20.

## Baselines
- **B1** cosine threshold: score = S_ij; the same CRC procedure picks a global threshold at α = 0.20 (this is what makes the set-size comparison fair).
- **B2** BM25 + Hungarian: BM25 (k1 = 1.2, b = 0.75) technique-as-query over controls; one-to-one Hungarian assignment (rectangular). Reports link F1. Included because one-to-one alignment is the usual "crosswalk" baseline.
- **B3** popularity prior: score = train link frequency of control j (ignores text).
- **B4** cosine × popularity: S_ij · b_j (a no-OT ablation of M).

## Nulls
- **N1** shuffled labels: permute the ground-truth link sets across test techniques. M's AUPRC must fall to ≤ base rate + 0.02 *above B3 on the same null* (popularity survives permutation, so the null tests the text signal).
- **N2** shuffled text: permute technique texts across techniques before scoring. M's AUPRC gain over B3 should vanish (≤ 0.01).

## Metrics (test side, averaged over 5 seeds)
AUPRC over all test pairs; Recall@10 (micro); CRC realised FNR; mean predicted set size; runtime.

## Success criteria (all must hold for "pass")
- **C1** AUPRC(M) ≥ max(AUPRC(B1), AUPRC(B3), AUPRC(B4)) + 0.02.
- **C2** Recall@10(M) ≥ Recall@10(B1) + 0.05.
- **C3** CRC validity: mean realised test FNR(M) ≤ 0.22 (α = 0.20 + 0.02 finite-sample tolerance).
- **C4** efficiency: mean set size(M) ≤ 0.90 × mean set size(B1) at the same α.
- **C5** N1: M's AUPRC on shuffled labels ≤ B3's AUPRC on shuffled labels + 0.02.
- **C6** N2: M's AUPRC gain over B3 with shuffled text ≤ 0.01.
- **C7** whole pipeline (5 seeds) < 120 s on a CPU.

## Exploratory (no pass threshold)
- **E1** gap detection: conformal p-value of max_j p̂_ij for the 96 non-mappable techniques vs mappable test techniques (AUROC; BH flags at q = 0.1).
- **E2** B2 one-to-one F1, for reference.

## Deviations policy
Any post-hoc change is logged in README.md with the original-spec numbers kept.
