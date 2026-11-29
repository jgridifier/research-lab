<!-- quant-scout-bot -->
# How to judge a codynfast variance-ratio result (draft, from the 2026-11-25 power study and the 2026-11-29 judging prototype)

All evidence is SYNTHETIC (10 entities, AR(1) phi = 0.3, B = 199 shifts, 500 panels per cell). Source: `runs/2026-11-25-build/codyn/c4_results.json`, `runs/2026-11-29-build/codyn/judge_validate.json`.

| Check (`diagnostics()`) | Pass | Warn | Fail |
|---|---|---|---|
| shares | free volumes | none | rows sum to a constant: VR of a closed composition is 0 by construction (4.07e-17 verified); use raw volumes |
| min_T | T >= 62 (power 0.92 at signal = noise) | 20 <= T < 62 (power 0.51 at T = 20, 0.77 at T = 40) | T < 20 (power <= 0.36) |
| common_trend | linear trend explains < 50% of the community total | >= 50%: a wrapping null reads a shared trend as synchrony | none |
| rank_ties | <= 5% of within-period pairs tied | > 5% | none |
| missing | <= 5% of cells absent | > 5% (absent cells are filled with 0 for VR) | none |

**Size.** The raw-volume VR with the Hallett cyclic-shift null holds its size (either tail 0.042-0.060 for T = 10-62).
**Power.** At signal = noise (a = 1) the minimum T for 80% power on the tested grid is 62 (0.77 at T = 40 just misses). At half that signal power stays below 0.24 up to T = 62: a null result on weak compensation is not evidence of none.
**Trends.** One shared trend makes VR read synchrony 89-100% of the time at T >= 20; random-sign trends 9-12%. The pre-written warning (median entity trend R2 >= 50%) would never fire (median R2 0.17-0.19), so the rule was changed after seeing this, to the trend of the community total; on fresh seeds it flags 88-94% of shared-trend panels and 0-0.8% of null or compensation panels (3.6-9% of random-trend panels). This rule is post hoc and not pre-registered.
**Reading `null_test()`.** `fail`: do not interpret. `warn`: the reading is printed with the warnings. `pass`: compensatory / synchronous / no evidence.
