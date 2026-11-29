<!-- quant-scout-bot -->
# 2026-11-29 run folder

SYNTHETIC data only. The primary results for XD and for codyn C4, Lovell L2 and pim P2 were run on 2026-11-25 (right after their pre-registration, `runs/2026-11-25-build/PREREG.md`) but that run ended before anything was committed. They are published today from `runs/2026-11-25/xd/` and `runs/2026-11-25-build/{codyn,lovell,pim}/`, unchanged. Today's folder holds independent re-runs written without reading those scripts first, plus new work:

| Folder | What | Result (computed) |
|---|---|---|
| `codyn/sim_c4.py` | independent re-run of C4 (different seed order) | size either tail 0.046-0.072 at T >= 20 (band 0.02-0.08); power at a = 1.0: 0.49 (T = 20), 0.632 (30), 0.798 (40), 0.924 (62); min T for 0.80 is 62 (40 misses by 0.002, inside the 0.01 Monte-Carlo SE); a = 0.5 never reaches 0.19; shared trend: 0.82-1.0 false synchrony; random-sign trend: 0.08-0.12. Agrees with the 11-25 run. |
| `codyn/judge.py`, `test_judge.py`, `judge_validate.py`, `HOW_TO_JUDGE.md` | codynfast step 4 judging-layer prototype | 6 tests pass; post-hoc common-trend rule flags 88-94% of shared-trend panels, 0-0.8% of null and compensation panels (fresh seeds). |
| `lovell/bench_l2.py`, `proprrs/` | plain NumPy / Numba / Rust re-implementation of L2 | NumPy 0.035 s at 500 and 5.13 s at 5,000 (bar 3 s); Numba 0.11 and 10.8 s; Rust (rayon, counts only) 0.043 and 4.24 s. The 11-25 fused implementation (2.25 s at 5,000) is the one that meets the bar; here no plain path does, and Rust is only 1.2x faster than plain NumPy, nowhere near 5x. Parity to proprlite: rho 6e-16, p identical (200 of 200). |
| `pim/bench_p2.py` | independent re-run of P2 on the same panel | NumPy batched 7.50 s (bar 2.0 s, miss); Numba 0.40 s (pass); Rust 0.60 s (0.67x of Numba). Parity max |dbeta| 6.6e-16 (Numba vs NumPy), 2.8e-16 and 3.6e-16 vs the scalar fit. Agrees with 11-25. |
| `xd/` | second, independent XD port (xdnp.py), parity vs Bovy's C | log-likelihood within 3e-13 after 500 iterations, parameters within 2.1e-6 (the 1e-6 bar is missed); first version diverged until the M-step covariance was symmetrised (round-off asymmetry grew about 1.4x per iteration). Numba E-step was slower than vectorised NumPy (11.7 s vs 1.6 s for 500 iterations at n = 2,000). A full re-run of A2/A3/A4 with this port was started and stopped to free the CPU for the speed benchmark; no result is reported from it. |

Box notes: the default Rust toolchain on the box was unset (`rustup default stable` was run on 2026-11-29, rustc 1.100.1) to build the Rust candidates.
