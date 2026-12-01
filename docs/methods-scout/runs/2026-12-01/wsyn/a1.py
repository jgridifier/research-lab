"""A1: wpmf of 12 fails series vs rolling mean pairwise correlation (standard)."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, 'py'); import wsynpy as ws
from multiprocessing import Pool
BANDS = {'short_4_12w': (4, 12), 'medium_12_52w': (12, 52), 'long_52_156w': (52, 156)}
W = pd.read_csv('out/weekly_panel.csv', index_col=0, parse_dates=True)
fc = [c for c in W if c.startswith('FT')]
dates = W.index
def stats_for(X, f, masks):
    v = f.values(X)
    out = {}
    for b, (lo, hi) in BANDS.items():
        m = (f.ts[f.idx] >= lo) & (f.ts[f.idx] <= hi)
        a = np.abs(v[:, m])
        out[b] = float(np.nanmean(a))
        for mk, tm in masks.items():
            out[b + '|' + mk] = float(np.nanmean(a[tm])) if np.isfinite(a[tm]).any() else np.nan
    return out, v
def run(seg_name, seg, nsur=1000, seed=20261201):
    X = ws.cleandat3(np.log(W.loc[seg, fc].values.T + 1)); d = W.loc[seg].index
    f = ws.FastWPMF(X.shape[1])
    masks = {'stress2020': np.asarray((d >= '2020-03-01') & (d <= '2020-06-30'))} if seg_name != 'pre2020' else {}
    obs, v = stats_for(X, f, masks)
    rng = np.random.default_rng(seed)
    null = {k: [] for k in obs}
    for i in range(nsur):
        s, _ = stats_for(ws.aaft(X, rng), f, masks)
        for k in s: null[k].append(s[k])
    res = {k: dict(obs=obs[k], p=float((1 + np.sum(np.array(null[k]) >= obs[k])) / (nsur + 1)),
                   null_q95=float(np.nanquantile(null[k], 0.95)), null_mean=float(np.nanmean(null[k]))) for k in obs}
    return seg_name, res, v, f.ts[f.idx], d
if __name__ == '__main__':
    segs = {'full': slice(None), 'pre2020': slice(None, '2019-12-31'), 'post2020': slice('2020-01-01', None)}
    with Pool(3) as p:
        outs = p.starmap(run, [(k, s) for k, s in segs.items()])
    R = {k: r for k, r, *_ in outs}
    full = [o for o in outs if o[0] == 'full'][0]
    np.save('out/a1_wpmf_full.npy', full[2]); np.save('out/a1_ts.npy', full[3])
    # band-mean |wpmf| through time (full sample) for the chart
    v, ts = full[2], full[3]
    tl = pd.DataFrame({b: np.nanmean(np.abs(v[:, (ts >= lo) & (ts <= hi)]), axis=1) for b, (lo, hi) in BANDS.items()}, index=dates)
    tl.to_csv('out/a1_band_timeline.csv')
    # standard: 26-week rolling mean pairwise correlation of weekly dlog, circular-shift null
    D = np.log(W[fc] + 1).diff().dropna()
    def rollmean(Dv):
        df = pd.DataFrame(Dv)
        n = Dv.shape[1]; iu = np.triu_indices(n, 1)
        rc = df.rolling(26).corr()
        vals = []
        for t in range(25, len(df)):
            C = rc.loc[t].values; vals.append(C[iu].mean())
        return np.array(vals)
    obs_rc = rollmean(D.values)
    rng = np.random.default_rng(7)
    nulls = []
    for i in range(1000):
        Dv = D.values.copy()
        for j in range(Dv.shape[1]): Dv[:, j] = np.roll(Dv[:, j], rng.integers(26, len(Dv) - 26))
        nulls.append(rollmean(Dv))
    nulls = np.array(nulls)
    q95 = np.quantile(nulls, 0.95, axis=0); q95g = float(np.quantile(nulls.max(axis=1), 0.95))
    rdates = D.index[25:]
    st = (rdates >= '2020-03-01') & (rdates <= '2020-06-30')
    pd.DataFrame({'rollcorr': obs_rc, 'null_q95_pointwise': q95}, index=rdates).to_csv('out/a1_rollcorr.csv')
    std = dict(n_windows=int(len(obs_rc)), share_above_pointwise_q95=float(np.mean(obs_rc > q95)),
               share_above_naive_2_over_sqrt26=float(np.mean(obs_rc > 2 / np.sqrt(26))),
               global_q95_of_max=q95g, share_above_global=float(np.mean(obs_rc > q95g)),
               stress2020_mean=float(obs_rc[st].mean()), stress2020_max=float(obs_rc[st].max()),
               full_mean=float(obs_rc.mean()), max_date=str(rdates[np.argmax(obs_rc)].date()), max=float(obs_rc.max()),
               top5_dates=[str(x.date()) for x in rdates[np.argsort(obs_rc)[-5:]]],
               null_reps=1000, note="circular-shift null, 1000 reps; pointwise and global-max bands")
    # wpmf top windows per band
    top = {b: [str(x.date()) for x in tl[b].dropna().sort_values().index[-5:]] for b in BANDS}
    json.dump(dict(wpmf=R, standard_rollcorr=std, wpmf_top_dates=top), open('out/a1.json', 'w'), indent=1)
    print(json.dumps(dict(wpmf=R, standard_rollcorr=std, wpmf_top_dates=top), indent=1))
