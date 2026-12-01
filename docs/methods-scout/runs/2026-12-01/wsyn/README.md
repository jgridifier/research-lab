# Run 2026-12-01 · wavelet synchrony (wsyn) on Q1

Scheduled methods scout, aimed at Q1. Card: [m/wsyn-synchrony.html](../../../m/wsyn-synchrony.html) · edition [2026-12-01.html](../../../2026-12-01.html#wsyn-synchrony) · issue [#118](https://github.com/jgridifier/research-lab/issues/118).

- `PREREG.md`: bars written before any wsyn result on our data (about 2:35 PM ET), plus one logged deviation for A3.
- `found_via.md`: discovery log and watch candidates.
- `prep.py`: builds the weekly panel (NY Fed PD API fails PDFTD-*/PDFTR-*; OFR REPO-TRIV1_TV_*-F, Final vintage) and the monthly panel (adds the lab's Form PF copy). Public aggregates; the panels themselves are not committed.
- `wsynpy.py`: NumPy translation of wsyn 1.0.4 functions (GPL-3, like its source). `parity.py`/`parity.R`: R vs NumPy (out/parity.json).
- A0 `a0_vignette.R` (out/a0_vignette.txt) · A1 `a1.py` (out/a1.json) and post hoc `a1_windows.py` (out/a1_windows.json) · A2 `a2.R` full/pre2020/post2020 and `a2_std.py` · A2b `a2b.R` · A3 `a3.py` · A4 `a4_net.R` · A5 `a5.py` · charts `figs.py`.
- R env: R 4.5.3, wsyn 1.0.4 (CRAN) with fields/spam/dotCall64 from conda-forge. Python: NumPy/pandas/statsmodels.
