# DD-SIMCA on the Q2 mocks (2026-12-06)

SYNTHETIC mock ZBB books only (generator seed 20261113; the lab's Drive folder "Q2 mock ZBB datasets (synthetic, 2026-11-13)", box copy `/workspace/q2-mock-zbb/output`). The answer key (`ground_truth.json`) is used only for scoring.

- `PREREG.md`: written 2026-12-06 about 2:27 PM ET, before any run on the mocks.
- `py/prep.py`: six number-only features per program. `py/a1.py`: A1, three one-class models per mock against Mahalanobis and cross-fitted logistic regression, plus a member-subset null. `py/a2_a5.py`: A2 rolling windows, A3 walk-forward (no-change, OLS, ARDL(1,1), per-program SARIMAX(1,0,0)+budget), A4 reproduction of the ddsimca demo, A5 NumPy parity and timing. `py/figs.py`: figures.
- `out/*.json`: all numbers on the card (computed). `a1_points.json` holds synthetic program IDs and distances only.
- Environment: Python 3.13, ddsimca 1.1.0 (MIT, PyPI), prcv 1.3.0, numpy 2.5.4, scikit-learn 1.9.1, statsmodels 0.15.0.
- Deviation: `a1.py` first crashed while writing JSON (an int64 serialisation error) after printing identical cell results. It was fixed and re-run with the same seeds, and the exploratory blocks (OD/SD split, outlier removal) were added in that re-run. Both are labelled exploratory.
