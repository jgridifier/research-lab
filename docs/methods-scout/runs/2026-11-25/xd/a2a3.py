"""A2 (Q2.4 structure), A3 (Q2.3 noise share + denoised last change), A4(ii) noise-only null, A5 windows. PREREG 2026-11-25.
usage: a2a3.py BOOK SEED"""
import sys, json, time, numpy as np
from sklearn.mixture import GaussianMixture
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
import xd_core as X, q2data as Q, ebnmport as E
book, seed = sys.argv[1], sys.argv[2]; KS = range(1, 11); SEEDS5 = [20261125 + r for r in range(5)]
out = {'prereg': 'runs/2026-11-25-build/PREREG.md A2-A5', 'book': book, 'mock_seed': seed, 'data': 'SYNTHETIC Q2 mock ZBB'}

def xd_bic(d, Kset=KS):
    data = d['data']; cc = d['mask'].all(1); Xc = d['x'][cc]; Sbar = d['S'][cc].mean(0); fits = {}
    for K in Kset:
        fits[K] = X.fit_best(data, Xc, K, Sbar, SEEDS5, maxiter=1500, tol=1e-7)
    Kb = min(fits, key=lambda k: fits[k]['bic']); return Kb, fits

def gmm_bic(Xc, Kset=KS):
    g = {K: GaussianMixture(K, covariance_type='full', n_init=5, random_state=20261125, reg_covar=1e-6).fit(Xc) for K in Kset}
    Kb = min(g, key=lambda k: g[k].bic(Xc)); return Kb, g

def under_cov(f):
    a, m, V = f['a'], f['m'], f['V']; mu = a @ m
    return np.einsum('k,kab->ab', a, V + np.einsum('ka,kb->kab', m, m)) - np.outer(mu, mu)

t0 = time.time()
d = Q.load(book, seed); dT, L = Q.truth(book, d['ids'], d['years'], seed); types = Q.cluster_types(book)
cc = d['mask'].all(1); Xc = d['x'][cc]; ids_cc = d['ids'][cc]
Kx, fx = xd_bic(d); f = fx[Kx]; Kg, gm = gmm_bic(Xc); g = gm[Kg]
out['n_programs_xd'] = int(len(d['ids'])); out['n_complete_cases'] = int(cc.sum()); out['D'] = d['D']
out['K_bic'] = dict(xd=int(Kx), gmm=int(Kg)); out['bic_xd'] = {int(k): float(v['bic']) for k, v in fx.items()}; out['bic_gmm'] = {int(k): float(gm[k].bic(Xc)) for k in gm}
lab_x = f['resp'].argmax(1); lab_g = g.predict(Xc); lab_k = KMeans(Kx, n_init=10, random_state=20261125).fit_predict(Xc)
# A2: groups with >= 15 members on the complete-case set (primary), and on all XD-scored programs (secondary)
Gcc = Q.groups(L.loc[ids_cc], types=types); Gall = Q.groups(L, types=types)
a2 = {}
for name, mem in Gcc.items():
    fxx = Q.best_f1(lab_x[cc], ids_cc, mem); fgg = Q.best_f1(lab_g, ids_cc, mem); fkk = Q.best_f1(lab_k, ids_cc, mem)
    # secondary: all programs XD scores; GMM leaves incomplete programs unassigned (-1)
    lab_g_all = np.full(len(d['ids']), -1); lab_g_all[cc] = lab_g
    memall = Gall.get(name, mem)
    sx = Q.best_f1(lab_x, d['ids'], memall); sg = Q.best_f1(lab_g_all[lab_g_all >= 0], d['ids'][lab_g_all >= 0], memall)
    # recompute GMM F1 against full membership (unassigned count as misses)
    if sg[1] is not None:
        sel = lab_g_all == sg[1]; inm = np.array([i in memall for i in d['ids']]); tp = (sel & inm).sum(); pr = tp / sel.sum(); rc = tp / len(memall); sg = (float(2 * pr * rc / (pr + rc)), sg[1])
    a2[name] = dict(n_cc=len(mem), f1_xd=fxx[0], f1_gmm=fgg[0], f1_kmeans=fkk[0], xd_minus_gmm=fxx[0] - fgg[0], n_all=len(memall), f1_xd_all=sx[0], f1_gmm_all=sg[0])
out['A2'] = a2
out['A2_n_groups_xd_ge_gmm_plus_0.05'] = int(sum(v['xd_minus_gmm'] >= 0.05 for v in a2.values()))
# component summary (underlying), sorted by weight
o = np.argsort(-f['a']); out['xd_components'] = [dict(w=float(f['a'][k]), mean=f['m'][k].round(4).tolist(), sd=np.sqrt(np.diag(f['V'][k])).round(4).tolist()) for k in o]
out['gmm_components'] = [dict(w=float(g.weights_[k]), mean=g.means_[k].round(4).tolist(), sd=np.sqrt(np.diag(g.covariances_[k])).round(4).tolist()) for k in np.argsort(-g.weights_)]
# A3a noise share on complete cases
Cx = np.cov(Xc, rowvar=False); Ct = np.cov(dT[cc], rowvar=False); Cu = under_cov(f)
out['A3a'] = dict(noise_share_truth=float(1 - np.trace(Ct) / np.trace(Cx)), noise_share_xd=float(1 - np.trace(Cu) / np.trace(Cx)),
                  noise_share_moments=float(np.trace(d['S'][cc].mean(0)) / np.trace(Cx)), noise_share_gmm=float(1 - np.trace(np.cov(g.sample(200000)[0], rowvar=False)) / np.trace(Cx)))
out['A3a']['pass_xd_within_5pts'] = abs(out['A3a']['noise_share_xd'] - out['A3a']['noise_share_truth']) <= 0.05
# A3b denoised last change
pm, pc, _ = X.posterior(d['data'], f['a'], f['m'], f['V'])
last = d['mask'][:, -1]; xl = d['x'][last, -1]; tl = dT[last, -1]; s = np.sqrt(2) * d['F']['sigma'].to_numpy()[last]
eb = E.ebnm_ash(xl, s, float(np.median(xl)))
rm = lambda e: float(np.sqrt(np.mean(e ** 2)))
out['A3b'] = dict(n=int(last.sum()), rmse_raw=rm(xl - tl), rmse_ebnm_ash=rm(eb['post_mean'] - tl), rmse_xd=rm(pm[last, -1] - tl))
out['A3b']['xd_vs_ebnm_pct'] = 100 * (out['A3b']['rmse_xd'] / out['A3b']['rmse_ebnm_ash'] - 1)
# 90% interval coverage of the XD posterior for the last change (normal approx from posterior mean/sd)
sd_last = np.sqrt(pc[last, -1, -1]); out['A3b']['xd_cover90_normal_approx'] = float(np.mean(np.abs(pm[last, -1] - tl) <= 1.6449 * sd_last))
# A4(ii) noise only: same S_i and missing pattern, no true dispersion
rng = np.random.default_rng(20261125)
xn = np.array([rng.multivariate_normal(np.zeros(d['D']), S) for S in d['S']]); dn = dict(d); dn['x'] = np.where(d['mask'], xn, np.nan)
dn['data'] = X.Data.from_masked(np.where(d['mask'], xn, 0.0), d['S'], d['mask'])
Kn, fn = xd_bic(dn, range(1, 6)); Kgn, gn = gmm_bic(dn['x'][cc], range(1, 6))
out['A4ii'] = dict(K_xd=int(Kn), trace_under_xd=float(np.trace(under_cov(fn[Kn]))), mean_trace_S=float(np.mean(np.trace(d['S'], axis1=1, axis2=2))),
                   K_gmm=int(Kgn), trace_gmm=float(np.trace(np.cov(gn[Kgn].sample(200000)[0], rowvar=False))))
out['A4ii']['pass'] = out['A4ii']['K_xd'] == 1 and out['A4ii']['trace_under_xd'] < 0.1 * out['A4ii']['mean_trace_S']
# A5 windows (Corning-like only)
if book == 'Corning_mock':
    res = {}
    for nm, yrs in [('early', [2020, 2021, 2022, 2023]), ('late', [2022, 2023, 2024, 2025])]:
        dw = Q.load(book, seed, years=yrs); ccw = dw['mask'].all(1)
        Kw, fw = xd_bic(dw, range(1, 9)); Kgw, gw = gmm_bic(dw['x'][ccw], range(1, 9))
        res[nm] = dict(ids=dw['ids'], lab_x=fw[Kw]['resp'].argmax(1), ids_cc=dw['ids'][ccw], lab_g=gw[Kgw].predict(dw['x'][ccw]), K_xd=int(Kw), K_gmm=int(Kgw))
    import pandas as pd
    sx = pd.Series(res['early']['lab_x'], res['early']['ids']); tx = pd.Series(res['late']['lab_x'], res['late']['ids']); cx = sx.index.intersection(tx.index)
    sg = pd.Series(res['early']['lab_g'], res['early']['ids_cc']); tg = pd.Series(res['late']['lab_g'], res['late']['ids_cc']); cg = sg.index.intersection(tg.index)
    out['A5'] = dict(K_xd=[res['early']['K_xd'], res['late']['K_xd']], K_gmm=[res['early']['K_gmm'], res['late']['K_gmm']],
                     ari_xd=float(adjusted_rand_score(sx[cx], tx[cx])), n_xd=int(len(cx)), ari_gmm=float(adjusted_rand_score(sg[cg], tg[cg])), n_gmm=int(len(cg)))
out['seconds'] = time.time() - t0
np.savez_compressed(f'fit_{book}_{seed}.npz', a=f['a'], m=f['m'], V=f['V'], ga=g.weights_, gmu=g.means_, gV=g.covariances_)
json.dump(out, open(f'a2a3_{book}_{seed}.json', 'w'), indent=1, default=float)
print(json.dumps({k: v for k, v in out.items() if k not in ('bic_xd', 'bic_gmm', 'xd_components', 'gmm_components')}, indent=1, default=float))
