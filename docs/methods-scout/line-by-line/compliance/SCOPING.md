# Line-by-line compliance: methods-scout scoping (Dec 10, 2026, re-scope)

**For:** Jared (jgridifier) · **Author:** Quant · QR · research only.
**Definition (Jared, 2:38 PM):** line-by-line compliance is an information-structuring and reasoning method. Does A **support** B? Is C **covered** by A? Legal research, made rigorous with statistics.

**Framing (Jared, Dec 10, 3:24 PM):** the methods are general and judge-agnostic. Each takes outputs from *any* judge (an LLM, an NLI model, rules or humans); an LLM is one example, not a requirement. Users wrap the package with LLM helpers later. Every method now has its own page: see the [methods grid](index.html#methods).

**Formal object:**

- A bipartite (or richer) graph between a *requirement side* R (regulation lines, framework controls, threats, contract obligations) and an *evidence side* E (policies, controls, clauses, procedures).
- Each edge carries a judgment, supports / covers / contradicts / silent, with a calibrated probability.
- A requirement is a **gap** when no evidence covers it with enough confidence.
- The statistics layer sits on top of any scorer (TF-IDF, NLI, LLM judges, rules) and provides calibration, aggregation, coverage guarantees and FDR control.

**How citations were checked:** fetched on Dec 10, 2026. arXiv titles matched on the abstract page; DOIs were resolved through Crossref with title, venue and year matching. Nothing is cited from memory alone.

The earlier SEC financial line-item work stays live as a side track: `../w1-data-reconciliation.html`.

---

## 1. Method shortlist (20)

| # | Method | Home field | Score |
|---|---|---|---|
| 1 | [Conformal risk control for "covered" sets](../m/crc.html) | Distribution-free statistics | **5** |
| 2 | [Partial / unbalanced OT alignment of requirements ↔ controls](../m/partial-ot.html) | Applied math / OT | **5** |
| 3 | [Dawid–Skene / Bayesian annotator models to fuse judges](../m/dawid-skene.html) | Epidemiology / crowdsourcing | **5** |
| 4 | [Prediction-powered inference for coverage rates](../m/ppi.html) | Statistics | **5** |
| 5 | [Statistical stopping for screening (TAR recall guarantees)](../m/stopping.html) | Systematic reviews / e-discovery | **5** |
| 6 | [Conformal factuality for claim-level support](../m/conformal-factuality.html) | Conformal + NLP | 4 |
| 7 | [Document-level NLI aggregation (SummaC, ContractNLI spans)](../m/nli-aggregation.html) | Summarisation / contracts | 4 |
| 8 | [Unified alignment scoring (AlignScore)](../m/alignscore.html) | Factual consistency | 3 |
| 9 | [Calibration (temperature, isotonic) of NLI/LLM judges](../m/calibration.html) | ML | 4 |
| 10 | [Selective classification with a risk–coverage guarantee](../m/selective.html) | ML | 4 |
| 11 | [FDR-controlled gap detection (BH, e-BH)](../m/fdr-gaps.html) | Multiple testing | 4 |
| 12 | [Item response theory over requirements × judges](../m/irt.html) | Psychometrics | 4 |
| 13 | [Data programming / label models (weak-judge fusion)](../m/data-programming.html) | Weak supervision | 3 |
| 14 | [Submodular / weighted set cover for minimal control sets](../m/submodular-cover.html) | Combinatorial optimisation | 4 |
| 15 | [Abstract and bipolar argumentation frameworks](../m/argumentation.html) | AI & law / logic | 4 |
| 16 | [Probabilistic soft logic (hinge-loss MRFs) for rule + score fusion](../m/psl.html) | Statistical relational learning | 4 |
| 17 | [Normative / deontic compliance frameworks, LegalRuleML](../m/normative-types.html) | AI & law | 3 |
| 18 | [Sparse OT rationales for text matching](../m/sparse-ot-rationales.html) | NLP / OT | 4 |
| 19 | [Shapley attribution of which clause drives a verdict](../m/shapley-clauses.html) | XAI / game theory | 3 |
| 20 | [Fellegi–Sunter record linkage for control crosswalks](../m/fellegi-sunter.html) | Census statistics | 3 |

### Method cards

**1. Conformal risk control (CRC).** Angelopoulos, Bates, Fisch, Lei, Schuster (2022). *Conformal Risk Control.* https://arxiv.org/abs/2208.02814 · [distribution-free statistics]
- *Math:* pick λ̂ = inf{λ : (n/(n+1))·R̂_n(λ) + B/(n+1) ≤ α} for a monotone loss L_i(λ) ∈ [0, B]. Then E[L_{n+1}(λ̂)] ≤ α.
- *Compliance:* the predicted "covering controls" set for a requirement misses on average ≤ α of the truly covering items (a false-negative-rate guarantee). The same works for "supporting clauses".
- *Sauce:* the threshold scan is O(n log n). Group-conditional CRC (per regulation family) is a cheap extension.
- *Risks:* exchangeability between calibration and new requirements; the guarantee is marginal, not per requirement.

**2. Partial / unbalanced optimal transport.** Chapel, Alaya, Gasso (2020). *Partial Optimal Transport with Applications on Positive-Unlabeled Learning.* NeurIPS. https://arxiv.org/abs/2002.08276 · Chizat, Peyré, Schmitzer, Vialard (2018). *Scaling algorithms for unbalanced optimal transport problems.* https://arxiv.org/abs/1607.05816 · [OT]
- *Math:* min_T ⟨C, T⟩ − εH(T) + τ·KL(T1‖a) + τ·KL(Tᵀ1‖b), or the partial version with total mass s ≤ min(‖a‖, ‖b‖).
- *Compliance:* soft many-to-many alignment of requirements to controls. The **unmatched mass** on the requirement side is the coverage gap; the column marginals encode how broad each control is.
- *Sauce:* Sinkhorn scaling, GPU/Rust friendly. Learned marginals (control "breadth" priors) are the edge, and C1 below shows they matter. Fused-GW is the step up when both sides have hierarchy.
- *Risks:* ε/τ need tuning, and the alignment is transductive (it depends on the batch).

**3. Dawid–Skene and Bayesian annotation models.** Dawid, Skene (1979). *Maximum likelihood estimation of observer error-rates using the EM algorithm.* Applied Statistics 28(1). https://doi.org/10.2307/2346806 · Passonneau, Carpenter (2014). *The Benefits of a Model of Annotation.* TACL. https://doi.org/10.1162/tacl_a_00185 · [epidemiology / crowdsourcing]
- *Math:* each judge k has a confusion matrix π^(k). EM alternates between the posterior over the true label z_i ∝ ρ_z Π_k π^(k)_{z, y_ik} and re-estimating π and ρ.
- *Compliance:* fuse an LLM judge, an NLI model, keyword rules and a human spot-check into one calibrated verdict per edge, with each judge's measured error rates as a by-product.
- *Sauce:* EM over sparse judge × item matrices is linear in the labels. A hierarchical-Bayes version shares strength across regulation families.
- *Risks:* conditional independence between judges fails when LLM judges share training data; add a correlation term or use a few gold labels.

**4. Prediction-powered inference (PPI).** Angelopoulos, Bates, Fannjiang, Jordan, Zrnic (2023). *Prediction-Powered Inference.* Science 382. https://arxiv.org/abs/2301.09633 · [statistics]
- *Math:* θ̂_PP = mean of f(X) over N unlabeled items − mean of (f(X) − Y) over n labeled items, with valid CIs from the "rectifier".
- *Compliance:* "What share of the obligations in Regulation X does our policy cover?" Model judgments on all items plus a small human-labelled audit give a valid confidence interval: audit-grade coverage rates.
- *Sauce:* closed form, works with any judge.
- *Risks:* the labelled sample must be random.

**5. Statistical stopping for screening.** Callaghan, Müller-Hansen (2020). *Statistical stopping criteria for automated screening in systematic reviews.* Systematic Reviews 9. https://doi.org/10.1186/s13643-020-01521-4 · Cormack, Grossman (2016). *Engineering Quality and Reliability in Technology-Assisted Review.* SIGIR. https://doi.org/10.1145/2911451.2911510 · [systematic reviews / e-discovery]
- *Math:* during ranked review, a hypergeometric test of H₀: "recall < target" on the unscreened remainder. Stop when p < α.
- *Compliance:* while a human reviews ranked candidate evidence for a requirement, it tells them when they can stop with a stated recall guarantee, so "we found all supporting clauses" becomes testable.
- *Sauce:* O(1) updates per screened item.
- *Risks:* ranking drift; it assumes random sampling in the tail.

**6. Conformal factuality.** Mohri, Hashimoto (2024). *Language Models with Conformal Factuality Guarantees.* ICML. https://arxiv.org/abs/2402.10978 · [conformal + NLP]
- *Math:* split a statement into sub-claims, score each, and back off by dropping low-score claims until a conformal threshold guarantees P(all retained claims supported) ≥ 1 − α.
- *Compliance:* for "A supports B", it keeps only the sub-claims of B with a guaranteed support level and returns the rest as "unsupported".
- *Sauce:* claim decomposition can be rule-based for regulatory text (enumerated items).
- *Risks:* decomposition quality.

**7. Document-level NLI aggregation.** Laban, Schnabel, Bennett, Hearst (2022). *SummaC: Re-Visiting NLI-based Models for Inconsistency Detection in Summarization.* TACL. https://arxiv.org/abs/2111.09525 · Koreeda, Manning (2021). *ContractNLI.* Findings of EMNLP. https://arxiv.org/abs/2110.01799 · [summarisation / contracts]
- *Math:* an NLI matrix over (evidence sentence × claim sentence), aggregated by max per claim and then pooled, or a learned 1-D convolution over score histograms (SummaC-Conv).
- *Compliance:* support across long policies without one giant prompt, plus evidence-span rationales.
- *Sauce:* sentence-level NLI is cacheable and batchable; the max-pool runs as a sparse matrix operation.
- *Risks:* the NLI model needs CPU/GPU budget, and is miscalibrated off-domain (see #9).

**8. AlignScore.** Zha, Yang, Li, Hu (2023). *AlignScore: Evaluating Factual Consistency with a Unified Alignment Function.* ACL. https://arxiv.org/abs/2305.16739 · [factual consistency]
- A unified alignment model trained on many tasks, used as one judge in the fusion of #3. *Risks:* neural and opaque, so only use it under the calibration layer.

**9. Calibration of judges.** Guo, Pleiss, Sun, Weinberger (2017). *On Calibration of Modern Neural Networks.* ICML. https://arxiv.org/abs/1706.04599 · Desai, Durrett (2020). *Calibration of Pre-trained Transformers.* EMNLP. https://arxiv.org/abs/2003.07892
- *Math:* temperature scaling softmax(z/T), or isotonic regression on a held-out set. Reports ECE.
- *Compliance:* makes "0.8 covered" mean 80%, which every downstream guarantee needs.
- *Risks:* calibration shifts across regulation families.

**10. Selective classification.** Geifman, El-Yaniv (2017). *Selective Classification for Deep Neural Networks.* NeurIPS. https://arxiv.org/abs/1705.08500 · [ML]
- *Math:* choose a confidence threshold so that the risk on accepted items is ≤ r* with probability 1 − δ (binomial tail bound).
- *Compliance:* auto-decide the easy support/coverage edges with a guaranteed error rate and route the rest to a lawyer. The accepted share is the efficiency metric.
- *Risks:* a needs a decent calibration-set size per family.

**11. FDR-controlled gap detection.** Benjamini, Hochberg (1995). JRSS B. https://doi.org/10.1111/j.2517-6161.1995.tb02031.x · Wang, Ramdas (2022). *False discovery rate control with e-values.* JRSS B. https://arxiv.org/abs/2009.02824 · Bates et al. (2023) conformal p-values. https://arxiv.org/abs/2104.08279
- *Compliance:* per-requirement "no coverage" p-values (or e-values that stay valid under arbitrary dependence) yield a gap list with FDR ≤ q.
- *Sauce:* e-BH composes across judges and sessions (anytime-valid).
- *Risks:* power is low when the scores barely separate (C1's E1 shows exactly this).

**12. Item response theory.** Lalor, Wu, Yu (2016). *Building an Evaluation Scale using Item Response Theory.* EMNLP. https://arxiv.org/abs/1605.08889 · Polo et al. (2024). *tinyBenchmarks.* ICML. https://arxiv.org/abs/2402.14992 · [psychometrics]
- *Math:* P(judge k correct on item i) = σ(a_i(θ_k − b_i)), with item difficulty b_i and discrimination a_i.
- *Compliance:* finds which requirements are intrinsically ambiguous (high b, low a) and which judges are strong, and chooses a small gold set that ranks judges reliably.
- *Risks:* needs several judges over the same items.

**13. Data programming.** Ratner, De Sa, Wu, Selsam, Ré (2016). *Data Programming.* NeurIPS. https://arxiv.org/abs/1605.07723
- A generative label model over many labelling functions (regexes, keyword rules, crosswalk lookups) produces probabilistic labels. It is a transparent alternative to fine-tuning.

**14. Submodular / weighted set cover.** Nemhauser, Wolsey, Fisher (1978). Math. Programming 14. https://doi.org/10.1007/BF01588971 · Lin, Bilmes (2011). *A Class of Submodular Functions for Document Summarization.* ACL. https://aclanthology.org/P11-1052/
- *Math:* maximise F(S) = Σ_r min(Σ_{c∈S} p_rc, 1) − λ·cost(S). Greedy achieves (1 − 1/e) of the optimum.
- *Compliance:* the smallest control or policy set that covers a regulation with calibrated probability, and the marginal value of each control.
- *Sauce:* lazy greedy plus sparse p.
- *Risks:* the greedy objective needs calibrated inputs.

**15. Argumentation frameworks.** Dung (1995). *On the acceptability of arguments…* Artificial Intelligence 77. https://doi.org/10.1016/0004-3702(94)00041-X · Cayrol, Lagasquie-Schiex (2005). *On the Acceptability of Arguments in Bipolar Argumentation Frameworks.* ECSQARU (LNCS 3571). https://doi.org/10.1007/11518655_33 · [AI & law]
- *Math:* AF = (Args, attacks). Grounded, preferred and stable extensions; bipolar AFs add a support relation.
- *Compliance:* "clause A supports obligation B, exception E attacks A" becomes an explicit graph. The verdict is the acceptability of B, and probabilities on the edges give a probabilistic AF.
- *Sauce:* the grounded extension is computable in polynomial time, and an SAT encoding handles preferred semantics.
- *Risks:* building the graph from text is the bottleneck.

**16. Probabilistic soft logic.** Bach, Broecheler, Huang, Getoor (2017). *Hinge-Loss Markov Random Fields and Probabilistic Soft Logic.* JMLR 18. https://arxiv.org/abs/1505.04406
- *Math:* weighted first-order rules relaxed to hinge losses, giving convex MAP inference.
- *Compliance:* combines "if control covers sub-requirement and sub-requirement part-of requirement then covers requirement" with noisy text scores, so transitivity and exclusivity are enforced globally.
- *Sauce:* ADMM over a sparse rule graph.

**17. Normative compliance frameworks.** Hashmi, Governatori, Wynn (2016). *Normative requirements for regulatory compliance: An abstract formal framework.* Information Systems Frontiers 18. https://doi.org/10.1007/s10796-015-9558-1 · Athan et al. (2013). *OASIS LegalRuleML.* ICAIL. https://doi.org/10.1145/2514601.2514603
- A typology of obligations (achievement / maintenance / punctual; preemptive; perdurant) under defeasible deontic logic.
- *Compliance:* tells us which kind of "covered" applies. A maintenance obligation needs continuous evidence; a punctual one needs a single act.
- *Risks:* encoding effort.

**18. Sparse OT rationales.** Swanson, Yu, Lei (2020). *Rationalizing Text Matching: Learning Sparse Alignments via Optimal Transport.* ACL. https://arxiv.org/abs/2005.13111
- Constrained OT produces sparse, human-readable alignments between the sentences of two texts. These are rationales for why control text covers a requirement.

**19. Shapley attribution of clauses.** Lundberg, Lee (2017). *A Unified Approach to Interpreting Model Predictions.* NeurIPS. https://arxiv.org/abs/1705.07874
- *Math:* φ_i = Σ_S |S|!(n−|S|−1)!/n! · [v(S∪{i}) − v(S)] over clauses.
- *Compliance:* which clauses drive the "supported" verdict. It pairs with #15: Shapley over arguments.
- *Sauce:* with max-pool aggregators (#7), exact Shapley has a closed form via sorting.

**20. Fellegi–Sunter linkage for crosswalks.** Fellegi, Sunter (1969). JASA 64. https://doi.org/10.1080/01621459.1969.10501049
- An m/u-likelihood match weight on agreement patterns (shared keywords, family codes, cited references). It is a transparent crosswalk scorer that combines naturally with #2.

**Analogue benchmarks borrowed from other fields:** FEVER (Thorne et al. 2018, https://arxiv.org/abs/1803.05355), SciFact (Wadden et al. 2020, https://arxiv.org/abs/2004.14974), Evidence Inference (Lehman et al. 2019, https://arxiv.org/abs/1904.01606). For LLM-judge reliability: Fu et al. (2023) https://arxiv.org/abs/2311.00681.

---

## 2. Datasets with "covers / supports" ground truth

| Dataset | URL | Licence (checked Dec 10) | Size | Ground truth | Fit |
|---|---|---|---|---|---|
| **CTID Mappings Explorer: ATT&CK ↔ NIST 800-53 r5** (also CIS, cloud, VERIS) | https://github.com/center-for-threat-informed-defense/mappings-explorer · https://ctid.mitre.org/projects/mappings-explorer/ | **Apache-2.0** | ATT&CK 16.1: 5,314 "mitigates" links, 470 techniques × 109 controls, 96 non-mappable | Expert "control mitigates technique" links, with comments | **Primary #1** (C1 ran on it) |
| NIST SP 800-53 r5 OSCAL catalog | https://github.com/usnistgov/oscal-content | US government work (repo SPDX: NOASSERTION) | ~1,000 controls + enhancements | Evidence-side text | Required companion |
| MITRE ATT&CK STIX | https://github.com/mitre-attack/attack-stix-data | ATT&CK terms of use (repo SPDX: NOASSERTION) | Enterprise 16.1 = 46 MB | Requirement-side text | Required companion |
| **ContractNLI** | https://github.com/stanfordnlp/contract-nli | **CC BY 4.0** | 607 NDAs × 17 hypotheses | Entailed / contradicted / not-mentioned + evidence spans | **Primary #2** (support, with spans) |
| CUAD | https://huggingface.co/datasets/theatticusproject/cuad-qa · https://arxiv.org/abs/2103.06268 | **CC BY 4.0** | 510 contracts, 41 clause types | Clause-presence spans | Coverage: "does contract contain clause X" |
| LEDGAR (in LexGLUE) | https://huggingface.co/datasets/coastalcph/lex_glue | **CC BY 4.0** (HF tag) | ~80k provisions, 100 labels | Provision → category | Taxonomy mapping |
| LegalBench | https://huggingface.co/datasets/nguha/legalbench · https://arxiv.org/abs/2308.11462 | CC BY 4.0 (HF tag; individual tasks vary) | 162 tasks | Rule-application / entailment tasks | Judge-calibration subsets |
| ObliQA (RegNLP / RIRAG) | https://huggingface.co/datasets/RegNLP/ObliQA · https://arxiv.org/abs/2409.05677 | **Apache-2.0** (HF tag) | ~27k QA over ADGM regulations | Question → obligation passages | Regulatory retrieval and support |
| SciFact | https://huggingface.co/datasets/allenai/scifact | **CC BY-NC 2.0** (non-commercial) | 1.4k claims | Supports / refutes + rationales | Analogue; NC licence, research only |
| FEVER | https://huggingface.co/datasets/fever/fever | CC BY-SA 3.0 **and GPL-3.0 tags** on HF | 185k claims | Supported / refuted / NEI | **GPL tag, so benchmark only and not used now**, per Jared's no-GPL decision |
| NIST OLIR (800-53 ↔ ISO 27001, CSF 2.0 informative references) | https://csrc.nist.gov/projects/olir | US government | Many crosswalks | Expert crosswalk relationships | **Fetch got a 503 today.** ISO 27001 text is copyrighted, so only the ISO titles are usable |
| Secure Controls Framework | https://securecontrolsframework.com/ | Not checked (download behind a form) | 1,000+ controls × 100+ frameworks | Crosswalk links | Candidate; check licence first |
| CIS Controls (and mappings) | https://www.cisecurity.org/controls | Not checked; CIS terms (historically non-commercial) | 18 controls / 153 safeguards | Mappings to other frameworks | Candidate; check licence |
| COLIEE statute entailment | (site URL tried, 404) | Registration / memorandum required | Yearly | Statute → query entailment | Needs a sign-up; not verified |

**Recommended primaries:**
1. **CTID ATT&CK ↔ 800-53** for coverage: fully open text and labels, Apache-2.0, many-to-many, and an exact "covered by" semantics.
2. **ContractNLI** for support: CC BY 4.0, three-way labels plus evidence spans, the closest public analogue to "does clause A support obligation B".

**GPL note:** FEVER carries a GPL-3.0 tag on HF, so it is excluded for now. FinDKG (GPL) from the old scope is also excluded.

---

## 3. First wave (three pre-registrable runs)

**C1 (ran today):** partial/unbalanced OT with a learned control-breadth prior, isotonic calibration and conformal risk control. Data: CTID ATT&CK 16.1 ↔ 800-53 r5. Baselines: TF-IDF cosine threshold, BM25 + Hungarian, popularity prior, cosine × prior. Nulls: shuffled labels, shuffled text. See `runs/2026-12-10-c1/`.

**C2 (next): calibrated judge fusion on ContractNLI.**
- Judges: TF-IDF/BM25 span retrieval + a small NLI cross-encoder (CPU) + keyword rules + (optionally) an LLM judge.
- Fusion: Dawid–Skene (#3) with temperature/isotonic calibration (#9); selective classification (#10) at risk ≤ 5%.
- Baselines: each judge alone and a majority vote.
- Nulls: shuffled hypothesis ↔ document pairs.
- Success: fused ECE ≤ 0.05, and at a 5% risk level it auto-decides at least 10 points more pairs than the best single judge.

**C3: PPI coverage-rate estimate plus a stopping-rule audit.**
- Using C1/C2 scores, estimate "share of requirements covered" with PPI (#4) from n ∈ {25, 50, 100} gold labels. Simulate ranked human review with the Callaghan–Müller-Hansen stopping rule (#5).
- Baselines: labelled-only CI; a fixed "screen top-k" rule.
- Success: PPI CIs keep ≥ 90% coverage and are ≥ 30% narrower; the stopping rule achieves ≥ 95% recall in ≥ 95% of simulations with fewer items screened than top-k.

## 4. Library candidates (if the runs win)
- `coverot`: unbalanced/partial OT plus breadth priors plus CRC sets in a Rust Sinkhorn kernel.
- `judgefuse`: Dawid–Skene / IRT / calibration / selective classification for any judge stack.
- `auditstats`: PPI coverage rates, e-BH gap lists and screening stopping rules.

## 5. Decisions (answered by Jared, Dec 10)
1. **Focus:** line-by-line means **compliance** (does A support B? is C covered by A?). The SEC financial line-item work stays live as a side track and is no longer the main track.
2. **Data:** no GPL-licensed data for now (FEVER's GPL-3.0 tag, FinDKG and the Schreyer journal-entry set are out).
3. **Routines:** the earlier research checks and mandates stay paused.
4. **LLM judges:** approved as one input. The methods stay judge-agnostic: they take outputs from any judge (LLM, NLI model, rules, humans) and add calibration, fusion, coverage guarantees, stopping rules and rationales around them.

Still open (preference only): which domain after the security-framework proxy: contracts (ContractNLI), financial-regulation text (ObliQA-style), or internal policies (private, kept off GitHub)?
