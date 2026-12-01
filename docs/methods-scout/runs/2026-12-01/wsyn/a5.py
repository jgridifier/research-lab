"""A5 walk-forward benchmark (honest, expanding window). Target: 4-week-ahead change in log total fails to deliver."""
import sys, json, warnings, numpy as np, pandas as pd, statsmodels.api as sm
from statsmodels.tsa.statespace.sarimax import SARIMAX
sys.path.insert(0, 'py'); import wsynpy as ws
warnings.filterwarnings('ignore')
W = pd.read_csv('out/weekly_panel.csv', index_col=0, parse_dates=True)
fc = [c for c in W if c.startswith('FT')]; ftd = [c for c in fc if c.startswith('FTD')]
L = np.log(W[fc] + 1)
tot = np.log(W[ftd].sum(axis=1)); tri = np.log(W.TRIV1_TV_TOT)
d = tot.diff(); dtr = tri.diff()
n = len(W); H = 4
y = tot.shift(-H) - tot  # target at origin t
x1 = tot - tot.shift(4); x2 = tri - tri.shift(4)
# real-time synchrony feature: wpmf on data up to t only; latest valid time in band
def rt_feature(t):
    X = ws.cleandat3(L.iloc[:t + 1].values.T)
    f = ws.FastWPMF(X.shape[1]); v = f.values(X)
    out = []
    for lo, hi in [(4, 12), (12, 52)]:
        m = (f.ts[f.idx] >= lo) & (f.ts[f.idx] <= hi); a = np.abs(v[:, m]).mean(axis=1)
        ok = np.where(np.isfinite(a))[0]
        out.append((a[ok[-1]], int(t - ok[-1])) if len(ok) else (np.nan, -1))
    return out
start = int(np.searchsorted(W.index, pd.Timestamp('2018-01-03')))
S = {}; LAG = {}
for t in range(start - 120, n):
    (s, ls), (m, lm) = rt_feature(t); S[t] = (s, m); LAG[t] = (ls, lm)
feat = pd.DataFrame(S, index=['sync_short', 'sync_med']).T; feat.index = W.index[feat.index]
lagdf = pd.DataFrame(LAG, index=['lag_short', 'lag_med']).T
D = pd.DataFrame({'y': y, 'x1': x1, 'x2': x2, 'd0': d, 'd1': d.shift(1), 't0': dtr, 't1': dtr.shift(1), 't2': dtr.shift(2)}).join(feat)
preds = {k: [] for k in ['OLS', 'ARDL22_direct', 'SARIMAX101_X', 'OLS+sync_short', 'OLS+sync_short+med', 'mean']}
obs = []; dates = []
def ols(cols, tr, te):
    Xtr = sm.add_constant(tr[cols]); b = sm.OLS(tr.y, Xtr).fit()
    return float(b.predict(sm.add_constant(te[cols], has_constant='add')).iloc[0])
for t in range(start, n - H):
    tr = D.iloc[:t - H + 1].dropna()  # only targets fully observed by t
    te = D.iloc[[t]]
    if te[['x1', 'x2', 'sync_short', 'sync_med']].isna().any(axis=None): continue
    obs.append(float(D.y.iloc[t])); dates.append(W.index[t])
    preds['mean'].append(float(tr.y.mean()))
    preds['OLS'].append(ols(['x1', 'x2'], tr, te))
    preds['ARDL22_direct'].append(ols(['d0', 'd1', 't0', 't1', 't2'], tr, te))
    preds['OLS+sync_short'].append(ols(['x1', 'x2', 'sync_short'], tr, te))
    preds['OLS+sync_short+med'].append(ols(['x1', 'x2', 'sync_short', 'sync_med'], tr, te))
    # SARIMAX on weekly dlog fails with exog = dlog tri lagged 4 weeks (known at forecast time); refit every 4 weeks
    if (t - start) % 4 == 0 or 'sar' not in globals():
        ed = d.iloc[1:t + 1]; ex = dtr.shift(4).iloc[1:t + 1].fillna(0)
        sar = SARIMAX(ed.values, exog=ex.values, order=(1, 0, 1), trend='c').fit(disp=False); sar_t = t
    else:
        ed = d.iloc[1:t + 1]; ex = dtr.shift(4).iloc[1:t + 1].fillna(0)
        sar = sar.apply(ed.values, exog=ex.values)
    fx = dtr.shift(4).iloc[t + 1:t + 1 + H].values.reshape(-1, 1)
    preds['SARIMAX101_X'].append(float(np.sum(sar.forecast(H, exog=fx))))
obs = np.array(obs)
rm = {k: float(np.sqrt(np.mean((np.array(v) - obs) ** 2))) for k, v in preds.items()}
def dm(a, b, h=H):
    e = (np.array(preds[a]) - obs) ** 2 - (np.array(preds[b]) - obs) ** 2
    T = len(e); g = [np.mean((e[k:] - e.mean()) * (e[:T - k] - e.mean())) for k in range(h)]
    v = (g[0] + 2 * sum(g[1:])) / T
    from scipy.stats import norm
    st = e.mean() / np.sqrt(v); return float(st), float(2 * (1 - norm.cdf(abs(st))))
std = ['OLS', 'ARDL22_direct', 'SARIMAX101_X']; best = min(std, key=lambda k: rm[k])
res = dict(n_forecasts=len(obs), first=str(dates[0].date()), last=str(dates[-1].date()), rmse=rm, best_standard=best,
           ratio_sync_short_vs_best=rm['OLS+sync_short'] / rm[best], ratio_sync_both_vs_best=rm['OLS+sync_short+med'] / rm[best],
           dm_sync_short_vs_best=dm('OLS+sync_short', best), dm_sync_both_vs_best=dm('OLS+sync_short+med', best),
           realtime_feature_lag_weeks=dict(short_median=float(lagdf.lag_short.median()), med_median=float(lagdf.lag_med.median())),
           note='sync features are wpmf band means at the most recent time with a full cone of influence, computed on data up to the origin only')
json.dump(res, open('out/a5.json', 'w'), indent=1); print(json.dumps(res, indent=1))
