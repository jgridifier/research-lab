# C1: Is ATT&CK technique T covered by NIST 800-53 control C?
Run 2026-12-10 · pre-registered in `PREREG.md` (commit da6daed, 2:42 PM ET, before any results) · research only · all inputs public.

**In one line:** unbalanced OT with a learned control-breadth prior, isotonic calibration and conformal risk control **passes all 7 pre-registered criteria**. Two of them pass narrowly, and most of the signal comes from knowing which controls are broad rather than from the text.

## Setup
- 469 techniques with text, 109 controls and 5,263 expert "mitigates" links (base rate 10.4%) from CTID Mappings Explorer (ATT&CK 16.1 ↔ 800-53 r5).
- 5 seeds of a grouped 50/50 technique split (sub-techniques stay with their parent). The fit half is split again into train (prior, ε/τ grid) and cal (isotonic + CRC).
- Similarity: TF-IDF 1–2-gram cosine. Method M: unbalanced Sinkhorn with column marginals ∝ the train link counts. Coverage sets come from conformal risk control at α = 0.20 (the target per-technique miss rate).

## Results (mean of 5 seeds)
| Criterion | Threshold | Result | Pass |
|---|---|---|---|
| C1 AUPRC(M) ≥ best of B1/B3/B4 + 0.02 | ≥ 0.515 | **0.523** (B1 cosine 0.173, B3 popularity 0.495, B4 cosine×prior 0.489) | ✓ (narrow) |
| C2 Recall@10 ≥ B1 + 0.05 | ≥ 0.233 | **0.490** (B1 0.183; B3 0.479) | ✓ |
| C3 CRC realised miss rate ≤ 0.22 | ≤ 0.22 | **0.219** (per seed 0.18–0.28) | ✓ (narrow) |
| C4 set size ≤ 0.9 × B1 at the same α | ≤ 71.3 | **20.1 controls** (B1 needs 79.2) | ✓ |
| C5 shuffled-label null ≤ B3 on null + 0.02 | ≤ 0.515 | 0.484 | ✓ |
| C6 shuffled-text gain over B3 ≤ 0.01 | ≤ 0.01 | −0.013 | ✓ |
| C7 runtime < 120 s | < 120 s | 2.5 s | ✓ |

Exploratory:
- E1 gap detection fails: AUROC 0.52 for telling CTID's 96 non-mappable techniques from mappable ones, with similar BH flag rates (17% vs 19%). "Non-mappable" in CTID means "ATT&CK lists no mitigation", which text similarity can't see.
- E2: BM25 + Hungarian one-to-one F1 is 0.016 against M's 0.53. One-to-one crosswalk matching is the wrong model for coverage.

## Honest read
- **The text signal is real but small.** TF-IDF alone is weak (AUPRC 0.17). The popularity prior alone reaches 0.50, and OT adds about +0.03 AUPRC on top of it. The OT edge is how it *combines* text with control breadth (column marginals), which beats the naive product B4 (0.489).
- **The most useful practical result is set efficiency.** At the same target miss rate, the coverage set shrinks from 79 controls to 20 (a 75% smaller review list).
- **The CRC guarantee is marginal.** The per-seed miss rate ranged from 0.18 to 0.28. The mean meets α + 0.02, and single runs can exceed it.
- ε chose 0.1, the top of the registered grid, in 4 of 5 seeds. A wider grid is a follow-up, not a deviation.

## Next
- Swap TF-IDF for a calibrated NLI or cross-encoder judge, fused through Dawid–Skene (C2).
- Group-conditional CRC per control family.
- Use real ISO/CSF crosswalks once the NIST OLIR fetch works.

## Files
- `PREREG.md`
- `code/c1.py`, `code/download.sh`, `code/figure.py`
- `outputs/summary.json` (all seeds)
- `figures/c1_results.png`

## Deviations
None.
