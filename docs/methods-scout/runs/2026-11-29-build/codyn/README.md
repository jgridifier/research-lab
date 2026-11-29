<!-- quant-scout-bot -->
Judging-layer prototype for codynfast (build step 4, ticket #96), 2026-11-29. SYNTHETIC only.
- `judge.py`: `diagnostics()` and `null_test()`; `test_judge.py`: 6 tests, all pass (`pytest -q test_judge.py`, 2026-11-29).
- `judge_validate.py` / `judge_validate.json`: post-hoc validation of the common-trend rule on fresh seeds.
- `sim_c4.py` / `c4_results.json`: an independent re-run of the pre-registered C4 power study (the primary result is `runs/2026-11-25-build/codyn/c4_results.json`).
- `HOW_TO_JUDGE.md`: draft.
