"""Q2 inputs for XD (PREREG 2026-11-25). SYNTHETIC mock ZBB only. Observable features from the 2026-11-13 prep
(log actual by year, sigma_hat from budget-actual gaps); answer-key files used ONLY for scoring."""
import numpy as np, pandas as pd
import xd_core as X
SEEDS = {'20261113': '/workspace/scout/1113/data/', '20261123': '/workspace/scout/1123-build/data/'}
BOOKS = ['Corning_mock', 'MorganStanley_mock']

def load(book, seed='20261113', years=None, shuffle_rng=None):
    d = SEEDS[seed]; F = pd.read_csv(d + f'{book}_features.csv').set_index('program_id')
    yrs = sorted(int(c[1:]) for c in F.columns if c.startswith('y') and c[1:].isdigit())
    if years is not None: yrs = [y for y in yrs if y in years]
    Y = F[[f'y{t}' for t in yrs]].to_numpy(float)
    if shuffle_rng is not None:   # clusters-off null: permute each program's observed levels across its observed years
        Y = Y.copy()
        for i in range(len(Y)):
            o = np.flatnonzero(~np.isnan(Y[i])); Y[i, o] = Y[i, o][shuffle_rng.permutation(len(o))]
    dX = np.diff(Y, axis=1); mask = ~np.isnan(dX); D = dX.shape[1]
    sig = F['sigma'].to_numpy(float)
    keep = mask.sum(1) >= 2
    S = np.zeros((len(F), D, D))
    for i in range(len(F)):
        s2 = sig[i] ** 2; S[i][np.arange(D), np.arange(D)] = 2 * s2
        for t in range(D - 1): S[i, t, t + 1] = S[i, t + 1, t] = -s2   # MA(1): adjacent changes share one level's noise
    ids = F.index[keep]; x = np.where(mask, dX, 0.0)[keep]; m = mask[keep]; S = S[keep]
    data = X.Data.from_masked(x, S, m)
    return dict(ids=ids, x=np.where(m, x, np.nan), mask=m, S=S, data=data, years=yrs, D=D, F=F.loc[ids])

def truth(book, ids, years, seed='20261113'):
    d = SEEDS[seed]; K = pd.read_csv(d + f'{book}_KEY_true_levels.csv')
    W = K.pivot(index='program_id', columns='fiscal_year', values='true_usd').reindex(ids)[years]
    dT = np.diff(np.log(W.to_numpy(float)), axis=1)
    L = pd.read_csv(d + f'{book}_KEY_labels.csv').set_index('program_id').reindex(ids)
    return dT, L

def groups(L, min_n=15, types=None):
    """Planted groups: co-move clusters whole; trade-off clusters split by loading sign (types from the answer key)."""
    g = {}
    for c in L.cluster.dropna().unique():
        sub = L[L.cluster == c]
        if types and types.get(c) == 'tradeoff':
            for sgn, name in [(1, '+'), (-1, '-')]:
                ix = sub.index[np.sign(sub.loading) == sgn]
                if len(ix) >= min_n: g[f'{c}{name}'] = set(ix)
        elif len(sub) >= min_n: g[c] = set(sub.index)
    return g

def cluster_types(book):
    import json
    G = json.load(open(f'/workspace/q2-mock-zbb/output/{book}/ground_truth.json'))
    return {c['cluster_id']: c['type'] for c in G['latent_clusters']}

def best_f1(labels, ids, members):
    ids = np.asarray(ids); best = (0.0, None)
    inm = np.array([i in members for i in ids]); P = inm.sum()
    for k in np.unique(labels):
        sel = labels == k; tp = (sel & inm).sum()
        if tp == 0: continue
        prec = tp / sel.sum(); rec = tp / len(members); f = 2 * prec * rec / (prec + rec)
        if f > best[0]: best = (float(f), int(k))
    return best
