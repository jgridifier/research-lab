"""B walk-forward benchmark (PREREG 2026-11-25): forecast each program's FY2025 change in log actual using data through FY2024.
usage: b_wf.py BOOK SEED. SYNTHETIC mocks; answer key only for the 'true change' score."""
import sys, json, warnings, numpy as np, pandas as pd, statsmodels.api as sm
from scipy import stats
from statsmodels.tsa.statespace.sarimax import SARIMAX
import xd_core as X, q2data as Q
warnings.filterwarnings('ignore')
book, seed = sys.argv[1], sys.argv[2]
d = Q.load(book, seed); F = d['F']; yrs = d['years']; dT, L = Q.truth(book, d['ids'], yrs, seed)
x = d['x']; D = d['D']; sig = F['sigma'].to_numpy(float)
tgt = x[:, -1]; ok = ~np.isnan(tgt) & ~np.isnan(x[:, -2]); hist = x[:, :-1]   # need FY2024 change observed and FY2025 target
fn = F['function'].astype(str).to_numpy()
# function-group mean change by year (from observed history; prior-year value is the exog)
H = pd.DataFrame(hist, index=d['ids']); H['fn'] = fn; fmean = H.groupby('fn').mean()
def fx(i, t): return float(fmean.loc[fn[i], t]) if not np.isnan(fmean.loc[fn[i], t]) else 0.0
pred = {}
pred['no change'] = np.zeros(len(x))
# per-program OLS trend on log levels through FY2024
Y = F[[f'y{t}' for t in yrs]].to_numpy(float)[:, :-1]; tt = np.array(yrs[:-1], float)
sl = np.full(len(x), np.nan)
for i in range(len(x)):
    o = ~np.isnan(Y[i])
    if o.sum() >= 3: sl[i] = np.polyfit(tt[o], Y[i, o], 1)[0]
pred['OLS trend per program'] = np.nan_to_num(sl)
# pooled ARDL(1,1): dy_t = a + b dy_{t-1} + c fmean_{t-1}
rows = []
for i in range(len(x)):
    for t in range(1, hist.shape[1]):
        if not np.isnan(hist[i, t]) and not np.isnan(hist[i, t - 1]): rows.append((hist[i, t], hist[i, t - 1], fx(i, t - 1)))
R = np.array(rows); ar = sm.OLS(R[:, 0], sm.add_constant(R[:, 1:])).fit()
pred['pooled ARDL(1,1)'] = np.array([ar.params @ [1, hist[i, -1] if not np.isnan(hist[i, -1]) else 0, fx(i, hist.shape[1] - 1)] for i in range(len(x))])
ar0 = sm.OLS(R[:, 0], sm.add_constant(R[:, 1])).fit()
# per-program SARIMAX(1,0,0)+c and +X
sar = np.empty(len(x)); sarx = np.empty(len(x)); nfb = 0
for i in np.flatnonzero(ok):
    o = ~np.isnan(hist[i]); v = hist[i, o]; ex = np.array([fx(i, t - 1) if t > 0 else 0.0 for t in np.flatnonzero(o)])
    try:
        if len(v) < 3: raise ValueError
        sar[i] = SARIMAX(v, order=(1, 0, 0), trend='c').fit(disp=False).forecast(1)[0]
        sarx[i] = SARIMAX(v, exog=ex, order=(1, 0, 0), trend='c').fit(disp=False).forecast(1, exog=[[fx(i, hist.shape[1] - 1)]])[0]
        if not (np.isfinite(sar[i]) and np.isfinite(sarx[i]) and abs(sar[i]) < 2 and abs(sarx[i]) < 2): raise ValueError
    except Exception:
        nfb += 1; sar[i] = ar0.params @ [1, hist[i, -1]]; sarx[i] = pred['pooled ARDL(1,1)'][i]
pred['SARIMAX(1,0,0) per program'] = sar; pred['SARIMAX(1,0,0)+X per program'] = sarx
# XD on stacked 3-change windows observable through FY2024
W, M, S = [], [], []
def S3(s2):
    A = np.diag([2 * s2] * 3); A[0, 1] = A[1, 0] = A[1, 2] = A[2, 1] = -s2; return A
for i in range(len(x)):
    for t0 in range(0, hist.shape[1] - 2):
        w = hist[i, t0:t0 + 3]; m = ~np.isnan(w)
        if m.sum() >= 2: W.append(np.nan_to_num(w)); M.append(m); S.append(S3(sig[i] ** 2))
W, M, S = np.array(W), np.array(M), np.array(S); dat = X.Data.from_masked(W, S, M); Wc = W[M.all(1)]
fits = {K: X.fit_best(dat, Wc, K, S[M.all(1)].mean(0), [20261125 + r for r in range(3)], maxiter=1500, tol=1e-7) for K in range(1, 9)}
Kb = min(fits, key=lambda k: fits[k]['bic']); f = fits[Kb]
px_obs = np.zeros(len(x)); px_true = np.zeros(len(x))
for i in np.flatnonzero(ok):
    w = np.array([hist[i, -2], hist[i, -1], 0.0]); m = np.array([not np.isnan(hist[i, -2]), True, False]); w = np.nan_to_num(w)
    Si = S3(sig[i] ** 2); o = np.flatnonzero(m)
    # E[x3 | x_o] under the noisy mixture (V_j + S_i); E[v3 | x_o] = deconvolved
    lw = []; cx = []; cv = []
    for k in range(Kb):
        T = f['V'][k] + Si; mu = f['m'][k]
        Too = T[np.ix_(o, o)]; r = w[o] - mu[o]; sol = np.linalg.solve(Too, r)
        lw.append(np.log(f['a'][k]) + stats.multivariate_normal(mu[o], Too).logpdf(w[o]))
        cx.append(mu[2] + T[2, o] @ sol); cv.append(mu[2] + f['V'][k][2, o] @ sol)
    lw = np.array(lw); p = np.exp(lw - lw.max()); p /= p.sum(); px_obs[i] = p @ np.array(cx); px_true[i] = p @ np.array(cv)
pred['XD conditional (observed target)'] = px_obs; pred['XD deconvolved (true target)'] = px_true
res = {'prereg': 'runs/2026-11-25-build/PREREG.md B', 'book': book, 'mock_seed': seed, 'n': int(ok.sum()), 'xd_K': int(Kb), 'sarimax_fallbacks': nfb,
       'ardl_params': ar.params.tolist(), 'rmse_vs_observed': {}, 'rmse_vs_true': {}}
for k, v in pred.items():
    res['rmse_vs_observed'][k] = float(np.sqrt(np.mean((v[ok] - tgt[ok]) ** 2))); res['rmse_vs_true'][k] = float(np.sqrt(np.mean((v[ok] - dT[ok, -1]) ** 2)))
for sc, target, xdname in [('observed', tgt, 'XD conditional (observed target)'), ('true', dT[:, -1], 'XD deconvolved (true target)')]:
    tab = res[f'rmse_vs_{sc}']; others = {k: v for k, v in tab.items() if not k.startswith('XD')}; best = min(others, key=others.get)
    e1 = (pred[xdname][ok] - target[ok]) ** 2; e0 = (pred[best][ok] - target[ok]) ** 2; tst = stats.ttest_rel(e1, e0)
    res[f'vs_best_{sc}'] = dict(best_other=best, xd_pct_vs_best=100 * (tab[xdname] / tab[best] - 1), paired_t=float(tst.statistic), p_two_sided=float(tst.pvalue),
                                promising=bool(tab[xdname] <= 0.97 * tab[best] and tst.pvalue < 0.10))
json.dump(res, open(f'b_wf_{book}_{seed}.json', 'w'), indent=1); print(json.dumps(res, indent=1))
