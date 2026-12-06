"""Post hoc (not pre-registered), added 2026-12-01 ~2:50 PM ET for Q1.2: band-mean |wpmf| in the March-2023 and late-2025
windows (plus 2020 again, and a calm reference) vs a window-specific AAFT null (1,000), full sample. Same code path as A1."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, 'py'); import wsynpy as ws
from a1 import BANDS, W, fc, stats_for
X = ws.cleandat3(np.log(W[fc].values.T + 1)); d = W.index
f = ws.FastWPMF(X.shape[1])
win = {'stress2020_MarJun': ('2020-03-01', '2020-06-30'), 'bank2023_MarMay': ('2023-03-01', '2023-05-31'),
       'late2025_AugDec': ('2025-08-01', '2025-12-31'), 'calm2017': ('2017-01-01', '2017-12-31')}
masks = {k: np.asarray((d >= a) & (d <= b)) for k, (a, b) in win.items()}
obs, v = stats_for(X, f, masks)
rng = np.random.default_rng(20261202); null = {k: [] for k in obs}
for i in range(1000):
    s, _ = stats_for(ws.aaft(X, rng), f, masks)
    for k in s: null[k].append(s[k])
rc = pd.read_csv('out/a1_rollcorr.csv', index_col=0, parse_dates=True)
res = {}
for k in obs:
    nv = np.array(null[k]); ok = np.isfinite(nv)
    res[k] = dict(obs=obs[k], p=(float((1 + np.sum(nv[ok] >= obs[k])) / (ok.sum() + 1)) if np.isfinite(obs[k]) else None),
                  null_q95=float(np.nanquantile(nv, .95)) if ok.any() else None)
std = {w: dict(mean=float(rc.loc[a:b, 'rollcorr'].mean()), max=float(rc.loc[a:b, 'rollcorr'].max()),
               share_above_pointwise_q95=float((rc.loc[a:b, 'rollcorr'] > rc.loc[a:b, 'null_q95_pointwise']).mean())) for w, (a, b) in win.items()}
json.dump(dict(note=__doc__, windows=win, wpmf=res, rollcorr=std), open('out/a1_windows.json', 'w'), indent=1)
print(json.dumps(dict(wpmf=res, rollcorr=std), indent=1))
