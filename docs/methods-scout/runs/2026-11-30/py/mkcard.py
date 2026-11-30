import json
card={
 "issue":116,
 "name":"Compositional data analysis (Aitchison log-ratio balances; compositions, zCompositions)",
 "title":"Dividends, buybacks and retained earnings: what closure hides",
 "field":"geochemistry and genomics (Aitchison's analysis of parts of a whole, Math. Geosciences)",
 "what":"Treats the payout mix of dividends, buybacks and retained earnings as parts of a whole and analyses log-ratios between them.",
 "verdict":"Interesting",
 "grade":"well established at home (geochemistry); contested on zeros and coordinate choice",
 "pick_eff":"M",
 "pick_line":"Zero-aware hurdle model for the payout mix with a size-aware closure null, scored walk-forward against ARDL.",
 "data":"Public filings (Fed DFAST 2013–2025 results, FR Y-9C payouts 2013–2025, SCB 2021–2025); descriptive only",
 "one":"Raw dividend and buyback shares look unrelated (r +0.02); closure alone would give −0.35, so they move together.",
 "picture":{"type":"images","la":"Usual view: raw shares, r = +0.02, read as no link","a":"../fig/2026-11-30/coda_raw.png","lb":"Compositional view: closure-adjusted, proportionality +0.53 vs null −0.34 to −0.09","b":"../fig/2026-11-30/coda_ternary.png"},
 "findings":[
  {"h":"Closure hides a positive link between dividends and buybacks.",
   "t":"342 firm-years with positive net income, 289 with retained earnings above 0 (2013–2025, 13 test years). Raw correlation of dividends/NI and buybacks/NI is +0.023. A within-year null that shuffles each part's share independently and recloses gives −0.352 (95% band −0.427 to −0.272), so the observed value is far above what closure alone produces. On the 167 firm-years with all three parts positive, the log-ratio proportionality of dividends and buybacks is ρ = +0.53 against a null band of −0.34 to −0.09 (2,000 shuffles). By era: raw correlation +0.19 (2013–19) → −0.01 (2020–25); ρ 0.64 → 0.54.",
   "note":"Pre-stated A2 bar met: the log-ratio statistic is outside its null band while the raw value sits far from its closure baseline. Computed. The link is mostly shared payout appetite (both rise as retention falls), not a causal channel.",
   "chart":{"type":"images","la":"Usual view (raw shares)","a":"../fig/2026-11-30/coda_raw.png","lb":"Compositional view (ternary of dividends, buybacks, retained)","b":"../fig/2026-11-30/coda_ternary.png"}},
  {"h":"The stress path barely moves how much firms pay or which channel they use.",
   "miss":True,
   "t":"Year-fixed-effects regressions on within-year z-scored stress variables, firm-clustered. b1 = ln(payout/retained), n = 250: drawdown +0.17 (t +0.78), pre-tax income +0.31 (t +0.92), loan-loss rate −0.15 (t −0.68). b2 = ln(dividends/buybacks), n = 211: drawdown −0.26 per SD (cluster t −1.77, within-year shuffle p = 0.029), pre-tax income −0.16, loan losses −0.12. Same sign in both eras (−0.23, −0.39) and in every leave-one-year-out fit (−0.35 to −0.21). On the identical 211 rows the plain dividend-share OLS gives t −2.05, so the log-ratio adds nothing. On all 309 rows with any payout the share OLS shows nothing (t −0.37): firms paying only dividends dilute it.",
   "note":"Pre-stated A1 'promising' bar not met: cluster |t| < 2 and the standard share regression sees the same thing. Exploratory (not pre-registered), 2021–25 with the SCB (n = 74): SCB −1.40 per SD (t −2.12), drawdown +0.93 (t +1.76); read with the dividend add-on rule in mind. Standard payout/NI OLS drawdown slope is −0.034 and flips to +0.028 after dropping the 8 most extreme ratios (largest 7.58).",
   "chart":{"type":"images","la":"Coefficients on the two balances","a":"../fig/2026-11-30/coda_a1.png","lb":"Ternary (for reference)","b":"../fig/2026-11-30/coda_ternary.png"}},
  {"h":"Zeros are information: paying any dividend follows pre-tax income.",
   "t":"Among the 342 positive-income firm-years, 62.6% have a buyback, 87.7% a dividend, and 15.5% pay out more than they earn (retained ≤ 0). Logit of paying any dividend on the stress path: SA pre-tax income t +2.88; buyback present: drawdown t −0.44; paying out more than earnings: nothing (all |t| < 1.3). These zero patterns are modeled, not replaced.",
   "note":"Computed. Zero replacement would have invented buybacks for 128 firm-years; the essential-zero logic from the home field's critique literature applies (see Robust at home).",
   "chart":{"type":"hbars","title":"Share of 342 positive-income firm-years (computed, %)","max":100,"rows":[["Pays any dividend",87.7,"teal","87.7%"],["Has a buyback",62.6,"teal","62.6%"],["Pays out more than it earns",15.5,"amber","15.5%"]]}},
  {"h":"Walk-forward, the zero-aware hurdle model edges ARDL on dividend share; a log-ratio beats OLS on payout/NI.",
   "t":"Fit on earlier years only, test years 2016–2024. Next-year dividend share (176 firm-years): climatology 0.322, OLS 0.325, SARIMAX(1,0,0)+exog 0.251 (per firm where at least 7 obs, else ARDL), ARDL(1,0) 0.241, hurdle model without the lag 0.323, hurdle with lag 0.235 (−2.5% vs ARDL; better in 6 of 9 years; MSE difference −0.0028, 90% year-bootstrap CI −0.0049 to −0.0009). Next-year gross payout/NI (187 firm-years): climatology 0.689, OLS 0.671, ARDL 0.698, SARIMAX 0.735 (80 firm fits), log-ratio model 0.640 (−4.6% vs best standard).",
   "note":"Pre-stated bar (≤ 0.98 × best standard) met narrowly for dividend share (0.2349 vs threshold 0.2360) and for payout/NI. Only nine test years, so the year-bootstrap CI is optimistic; a structure tool first, no forecasting claim. Computed.",
   "chart":{"type":"hbars","title":"Walk-forward RMSE, next-year dividend share (lower is better)","max":0.35,"rows":[["OLS",0.3252,"muted","0.325"],["SARIMAX(1,0,0)+exog",0.2514,"amber","0.251"],["ARDL(1,0)",0.2408,"teal","0.241"],["Zero-aware hurdle + lag",0.2349,"teal","0.235"],["Climatology",0.3216,"muted","0.322"]]}}
 ]
}
json.dump(card,open('card.json','w'),indent=1,ensure_ascii=False)
