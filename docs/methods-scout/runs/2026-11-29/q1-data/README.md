# Q1 public data refresh, 2026-11-29

Fills the two Q1 data gaps listed in QUESTIONS.md. Public sources only; nothing private.

## CFTC Traders in Financial Futures (futures only)

- Source: CFTC historical compressed files `https://www.cftc.gov/files/dea/history/fut_fin_txt_2025.zip` and `fut_fin_txt_2026.zip`, downloaded 2026-11-29. Script: `refresh_tff.py` (re-run it to refresh again).
- `tff_ust_core_weekly.csv`: UST 2Y, 5Y and 10Y note futures, positions by trader class, weekly report dates **2025-01-07 to 2026-11-17** (98 weeks; CFTC has no report dated 2025-11-11).
- `tff_lev_net_short_ust_2y5y10y.csv`: leveraged-fund net short (short − long) summed over the three contracts, in thousands of contracts — the series the Q1 runs use (`lev_net_k`).
- Check against the lab copy (harmonized panel, futures only): on all 159 overlapping contract-weeks in 2025, open interest and leveraged-fund / asset-manager positions match **exactly** (max abs difference 0). The lab copy's gap (2025-12-30 to 2026-09-29) is now filled through 2026-11-17: 45 new weekly dates. A refreshed copy of the harmonized panel was written next to the lab copy on the box (`tff_panel_harmonized_refresh_2026-11-29.csv.gz`, not committed).

## Form PF (SEC Private Fund Statistics) publication dates

- `form_pf_publication_dates.csv`, one row per quarterly report 2014 Q4 – 2025 Q4 (43 reports; 2023 Q2 and Q3 were not found as separate reports: the series resumes with 2023 Q4 in the new format).
- sec.gov blocks automated downloads from this machine, so each report PDF was read from its Internet Archive copy of the official URL (`source_url`).
- `report_date_printed`: the date printed on the report cover (reports up to 2023 Q1). This is the best available publication date. One error on the source: the 2020 Q3 report's cover says May 5, 2020, before the quarter ended, so its date is left blank.
- From 2023 Q4 the reports print only the filings cut-off (`filings_received_through`), not a release date. For those, `publication_date_best` is the PDF's modification date, which lies after the cut-off and before the first web-archive capture; treat it as an estimate to within a few weeks.
- `first_web_archive_capture` is an upper bound only (captures are irregular).

## Effect on the PSI Q1.1 result (2026-11-24)

None. The PSI lead-lag pairs (fails, DVP, tri-party, prime-broker and reverse-repo borrowings) do not use the TFF series, so the refresh does not change any PSI input and Q1.1 was not re-run. The refreshed TFF series matters for Q1.5 (positioning vs funding), which has not been run yet; Form PF dates allow a publication-lag-aware alignment in future Q1 runs.
