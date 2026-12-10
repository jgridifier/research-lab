# C2: Does clause A support hypothesis B? A judge-agnostic statistics layer (ContractNLI)
Run 2026-12-10 · pre-registered in `PREREG.md` (commit 48b639e, 3:22 PM ET) with amendment A1 (commit 338fdd7, 3:25 PM ET; the amendment text says "3:30 PM", the commit time is the record), both before any result · research only · all inputs public (ContractNLI, CC BY 4.0).

**In one line:** the statistics layer does what it promises *as statistics* — calibration, conformal sets, prediction-powered intervals and simulated-judge fusion all pass — but with only today's weak real judges (a small NLI model, a BM25 rule, a hypothesis prior) there is nothing to fuse: the fused verdict is the prior. **Real-judge result: 4 of 8 pass. Simulation stress test: 4 of 4 pass.** The useful finding is a map of when fusion helps and when correlated judges make it hurt.

## What changed from the first registration
Jared's 3:24 PM ET change: no live LLM at the centre; the layer must take labels/scores from *any* judge. J1 (LLM) was dropped and replaced by simulated judges with set accuracy and error correlation. About 53 headless Codex CLI calls had already run on dev NDAs when the change arrived; they were stopped and **none of their outputs are used or committed**.

## Setup
- ContractNLI official splits: train 423 NDAs (thresholds, hypothesis prior), dev 61 NDAs / 1,037 pairs (all statistics-layer fitting), test 123 NDAs / 2,091 pairs (evaluation only).
- Real judges: **NLI** = `cross-encoder/nli-deberta-v3-xsmall` over the BM25 top-3 spans (gold evidence recall@3 = 0.61); **Lexical** = BM25 score threshold + negation-parity rule; **Prior** = train majority label per hypothesis.
- Primary fusion **BDS** = Bayesian Dawid–Skene: per-judge confusion matrices with Dirichlet(1 + dev counts), per-hypothesis class prior from train. Then top-label isotonic calibration (BDS-cal), split-conformal LAC sets (α = 0.10), selective abstention (dev error ≤ 5%), and PPI for the share of pairs that are "Entailment" (supported).
- Simulation: truth = real gold labels; 24 cells (K = 3/5 judges; equal accuracy 0.6/0.7/0.8 or one overconfident 0.85 "LLM-slot" judge + weak 0.65 judges; error correlation ρ = 0/0.3/0.6), 100 replicates each.

## Results vs pre-registered criteria (amendment A1)
| Criterion | Threshold | Result | Pass |
|---|---|---|---|
| K1 real: BDS macro-F1 ≥ best single real judge + 0.02, bootstrap LB > 0 | ≥ 0.637 | **0.619** vs Prior 0.617 (gain +0.002, 95% CI +0.000 to +0.004) | ✗ |
| K1s sim: gain ≥ 0.02 in ≥ 80% of ρ = 0 cells | ≥ 80% | **100%** (gains +0.08 to +0.28) | ✓ |
| K2 real: ECE(BDS-cal) ≤ 0.05 and < raw NLI ECE | ≤ 0.05 | **0.045** (raw NLI 0.391; BDS before calibration 0.212) | ✓ |
| K2s sim: BDS-cal ECE < overconfident strong judge ECE, all strong+weak cells | all | **6/6** (≈0.02 vs ≈0.12) | ✓ |
| K3 real: conformal miscoverage ≤ 0.12 at α = 0.10 | ≤ 0.12 | **0.098** (mean set size 1.69, reported only; 36% singletons) | ✓ |
| K3s sim: mean miscoverage in [0.08, 0.12] | [0.08, 0.12] | **0.102** | ✓ |
| K4 real: selective error ≤ 0.07 with answer rate ≥ 30% | ≥ 30% | answer rate **0.4%** (error 0) | ✗ |
| K5 real: 90% PPI coverage ≥ 0.87 at n = 50/100/200 | ≥ 0.87 | **0.908 / 0.902 / 0.926** | ✓ |
| K5s sim: PPI coverage ≥ 0.87 at n = 100, strong+weak cells | ≥ 0.87 | min **0.918** | ✓ |
| K6 real: PPI width ≤ 0.80 × classical at n = 100 | ≤ 0.80 | **0.856** (0.140 vs 0.163) | ✗ |
| K7 N1 shuffled documents: BDS ≤ Prior + 0.05 | ≤ 0.667 | 0.616 | ✓ |
| K8 N2 shuffled dev labels: BDS drops ≥ 0.10 | ≤ 0.519 | 0.617 | ✗ |

Other test macro-F1: NLI 0.397, Lexical 0.400, majority vote 0.510, unsupervised DS 0.498, STACK (secondary) 0.628. NLI temperature-scaled ECE 0.027.

## Reading the result
1. **The real judges are too weak to fuse.** The xsmall NLI model on retrieved spans scores 0.40 macro-F1, the rule 0.40, and the per-hypothesis prior alone 0.62. BDS correctly learns to trust the prior, so it equals it; K1 and K8 fail for the same reason (shuffling dev labels can't hurt a model that was already ≈ the prior). This is a judge-quality problem, not a statistics problem, and it is exactly the slot an LLM or a stronger NLI model fills.
2. **Calibration, conformal and PPI work with any judges.** The guarantees held on real data (miscoverage 9.8% at a 10% target; PPI coverage 0.90–0.93) and across all 24 simulated cells. PPI saves ~14% of interval width (~27% fewer audit labels for the same width) with these weak judges; in simulation, with better judges, PPI width falls to 0.32–0.61 of classical.
3. **Correlated judges are the failure mode.** With one strong judge plus weaker judges that share errors (ρ = 0.6) and no hypothesis prior, independent-judge fusion is **worse** than the strong judge alone (−0.05 for K = 3, −0.08 for K = 5; exploratory `gain_flat_prior`). Several prompts of the same LLM behave like correlated judges. A correlation-aware fusion is the obvious next method.
4. **Abstention needs a strong judge.** Getting dev error under 5% required confidence ≥ 0.9999, so almost nothing was answered.

## Deviations (logged after results; original-spec numbers kept above)
- **D1** NLI model: `nli-deberta-v3-base` was registered; it ran at ~6 pairs/s on the shared CPU (~55 min for all splits), so `nli-deberta-v3-xsmall` (same family, Apache-2.0) was used. Chosen before any score was seen. A base or large NLI rerun is a cheap follow-up.
- **D2** Exploratory additions: `gain_flat_prior` (fusion without the hypothesis prior) in the simulation, because the registered fusion includes the prior, which by itself is a 0.62 judge and inflates simulated gains. PPI++ (Angelopoulos, Duchi & Zrnic 2023) was registered as exploratory; it matched plain PPI here.
- NLI threshold t landed on the grid edge (0.30); not widened, as registered.

## Files
- `code/judgefusion.py`: the judge-agnostic layer (`fuse`, `confusions`, `posterior`, `isotonic_toplabel`, `temperature`, `conformal_sets`, `abstain_threshold`, `coverage_interval`).
- `code/nli_lex.py`: real judges. `code/analysis.py`: everything else. `code/figure.py`. `code/download.sh` fetches ContractNLI (not committed).
- `outputs/summary.json` (all numbers, per-judge confusion matrices, 24 simulation cells), `figures/c2_results.png`.
- Runtime: statistics layer on real judges 6 s; simulation 52 s; NLI inference ≈ 6 min CPU.

## Sources
- Koreeda & Manning (2021), *ContractNLI*, Findings of EMNLP. https://aclanthology.org/2021.findings-emnlp.164/
- Dawid & Skene (1979), *Applied Statistics* 28(1):20–28. https://doi.org/10.2307/2346806
- Angelopoulos, Bates, Fannjiang, Jordan & Zrnic (2023), *Prediction-powered inference*, Science 382:669–674. https://doi.org/10.1126/science.adi6000
- Angelopoulos, Duchi & Zrnic (2023), *PPI++*. https://arxiv.org/abs/2311.01453
- Guo, Pleiss, Sun & Weinberger (2017), *On calibration of modern neural networks*, ICML. https://arxiv.org/abs/1706.04599
- Angelopoulos & Bates (2021/2023), *A gentle introduction to conformal prediction*. https://arxiv.org/abs/2107.07511
- Sadinle, Lei & Wasserman (2019), *Least ambiguous set-valued classifiers*, JASA. https://arxiv.org/abs/1609.00451
- Geifman & El-Yaniv (2017), *Selective classification for deep neural networks*, NeurIPS. https://arxiv.org/abs/1705.08500
- He, Gao, Chen (2021), *DeBERTaV3*. https://arxiv.org/abs/2111.09543 ; model card https://huggingface.co/cross-encoder/nli-deberta-v3-xsmall
