"""A4(i) clusters-off null (PREREG 2026-11-25): each program's observed levels permuted across its observed years,
changes recomputed; XD with K by BIC (1..10, 5 starts) and best-F1 for the planted groups. usage: a4_shuffle.py BOOK R0 R1"""
import sys, json, numpy as np
import xd_core as X, q2data as Q
book, r0, r1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); out = []
types = Q.cluster_types(book)
for r in range(r0, r1):
    rng = np.random.default_rng(np.random.SeedSequence(20261125).spawn(40)[r if book == 'Corning_mock' else 20 + r])
    d = Q.load(book, '20261113', shuffle_rng=rng); _, L = Q.truth(book, d['ids'], d['years'])
    cc = d['mask'].all(1); Xc = d['x'][cc]; Sbar = d['S'][cc].mean(0)
    fits = {K: X.fit_best(d["data"], Xc, K, Sbar, [20261125 + k for k in range(2)], maxiter=600, tol=1e-7) for K in range(1, 7)}  # compute-budget deviation (addendum): K 1..6, 2 starts, 600 iterations
    Kb = min(fits, key=lambda k: fits[k]['bic']); lab = fits[Kb]['resp'].argmax(1)
    ids_cc = d['ids'][cc]; G = Q.groups(L.loc[ids_cc], types=types)
    out.append(dict(r=r, K=int(Kb), f1={g: Q.best_f1(lab[cc], ids_cc, m)[0] for g, m in G.items()}))
    print(out[-1], flush=True)
json.dump(out, open(f'a4_shuffle_{book}_{r0}_{r1}.json', 'w'), indent=1)
