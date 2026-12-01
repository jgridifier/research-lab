"""A3: size of the A1 wpmf band test and of the rolling-correlation reading on independent AR(1) panels with matched persistence."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, 'py'); import wsynpy as ws
from multiprocessing import Pool
BANDS = {'short_4_12w': (4, 12), 'medium_12_52w': (12, 52), 'long_52_156w': (52, 156)}
W = pd.read_csv('out/weekly_panel.csv', index_col=0, parse_dates=True)
fc = [c for c in W if c.startswith('FT')]
X0 = ws.cleandat3(np.log(W[fc].values.T + 1)); n = X0.shape[1]
PHI = np.array([np.corrcoef(x[:-1], x[1:])[0, 1] for x in X0])
f = ws.FastWPMF(n)
def bstats(X):
    v = f.values(X); a = np.abs(v)
    return np.array([np.nanmean(a[:, (f.ts[f.idx] >= lo) & (f.ts[f.idx] <= hi)]) for lo, hi in BANDS.values()])
def one(k, nsur=199):
    rng = np.random.default_rng(900000 + k)
    e = rng.standard_normal((len(PHI), n + 200)); x = np.zeros_like(e)
    for t in range(1, n + 200): x[:, t] = PHI * x[:, t - 1] + e[:, t]
    X = ws.cleandat3(x[:, 200:])
    obs = bstats(X)
    null = np.array([bstats(ws.aaft(X, rng)) for _ in range(nsur)])
    p = (1 + (null >= obs).sum(axis=0)) / (nsur + 1)
    D = np.diff(X, axis=1).T; iu = np.triu_indices(D.shape[1], 1)
    rc = np.array([np.corrcoef(D[t - 26:t].T)[iu].mean() for t in range(26, len(D) + 1)])
    return p, float(np.mean(rc > 2 / np.sqrt(26))), float(np.mean(np.abs(rc) > 2 / np.sqrt(26)))
if __name__ == '__main__':
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 6) as pool:
        res = pool.map(one, range(300))
    P = np.array([r[0] for r in res])
    out = dict(n_panels=300, n_surrogates=199, phi=PHI.round(4).tolist(),
               size_wpmf_band_test={b: float(np.mean(P[:, i] < 0.05)) for i, b in enumerate(BANDS)},
               size_any_band=float(np.mean((P < 0.05).any(axis=1))),
               rollcorr_share_windows_above_naive=float(np.mean([r[1] for r in res])),
               rollcorr_share_windows_outside_naive_abs=float(np.mean([r[2] for r in res])),
               rollcorr_panels_with_any_window_above=float(np.mean([r[1] > 0 for r in res])))
    json.dump(out, open('out/a3.json', 'w'), indent=1); print(json.dumps(out, indent=1))
