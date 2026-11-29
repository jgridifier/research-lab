"""P2 (runs/2026-11-25-build/PREREG.md): backend benchmark, 10,000 within-year permutation refits of the joint logit PIM. Panel = public DFAST/Y-9C rows (descriptive)."""
import json, os, sys, time, subprocess, numpy as np, pandas as pd
from numba import njit, prange
from scipy.special import expit
from pimfast import within_pairs, perm_fit, fit
P0 = pd.read_csv('q3_pim_panel.csv'); rows = json.load(open('perm_rows.json'))['perm_rows']; D = P0.iloc[rows]
D = D.iloc[np.argsort(D.year.values, kind='stable')]
X = D[['drawdown', 'income_pretax_net_rate']].values.astype(float); Y = D.payout_rwa.values.astype(float); yr = D.year.values
pairs = within_pairs(yr); Z = X[pairs[:, 1]] - X[pairs[:, 0]]; blocks = [np.flatnonzero(yr == y) for y in np.unique(yr)]
N = 10000
def make_perms(seed):
    rng = np.random.default_rng(seed); out = np.tile(np.arange(len(Y)), (N, 1))
    for ix in blocks: out[:, ix] = ix[rng.random((N, len(ix))).argsort(1)]
    return out
@njit(parallel=True, cache=True)
def nb_perm(Z, Y, pa, pb, perms, tol, maxit):
    m, k = perms.shape[0], Z.shape[1]; npair = Z.shape[0]; out = np.zeros((m, 2))
    for r in prange(m):
        I = np.empty(npair)
        for q in range(npair):
            yi = Y[perms[r, pa[q]]]; yj = Y[perms[r, pb[q]]]
            I[q] = 1.0 if yi < yj else (0.5 if yi == yj else 0.0)
        b0 = 0.0; b1 = 0.0
        for it in range(maxit):
            u0 = 0.0; u1 = 0.0; h00 = 0.0; h01 = 0.0; h11 = 0.0
            for q in range(npair):
                e = b0 * Z[q, 0] + b1 * Z[q, 1]; p = 1.0 / (1.0 + np.exp(-e)); w = p * (1 - p); r_ = I[q] - p
                u0 += Z[q, 0] * r_; u1 += Z[q, 1] * r_
                h00 += w * Z[q, 0] * Z[q, 0]; h01 += w * Z[q, 0] * Z[q, 1]; h11 += w * Z[q, 1] * Z[q, 1]
            det = h00 * h11 - h01 * h01
            b0 += (h11 * u0 - h01 * u1) / det; b1 += (-h01 * u0 + h00 * u1) / det
            if max(abs(u0), abs(u1)) < tol: break
        out[r, 0] = b0; out[r, 1] = b1
    return out
def np_run(perms):
    # NumPy batched Newton on the same permutations (pimfast.perm_fit draws its own; here we re-implement with supplied perms)
    k = 2; ZZ = (Z[:, :, None] * Z[:, None, :]).reshape(len(Z), 4); out = np.empty((N, 2))
    for s in range(0, N, 2000):
        Yp = Y[perms[s:s+2000]]; m = len(Yp)
        I = (Yp[:, pairs[:, 0]] < Yp[:, pairs[:, 1]]) + 0.5 * (Yp[:, pairs[:, 0]] == Yp[:, pairs[:, 1]]); b = np.zeros((m, 2))
        for it in range(30):
            p = expit(b @ Z.T); U = (I - p) @ Z; H = ((p * (1 - p)) @ ZZ).reshape(m, 2, 2)
            b += np.linalg.solve(H, U[:, :, None])[:, :, 0]
            if np.max(np.abs(U)) < 1e-10: break
        out[s:s+m] = b
    return out
perms = make_perms(20261125); pa, pb = pairs[:, 0].copy(), pairs[:, 1].copy()
nb_perm(Z, Y, pa, pb, perms[:50], 1e-10, 30)  # compile
res = dict(n=len(Y), pairs=len(pairs), nperm=N, ncpu_pinned=4)
tn, tb = [], []
for r in range(3):
    t0 = time.perf_counter(); Bn = np_run(perms); tn.append(time.perf_counter() - t0)
for r in range(3):
    t0 = time.perf_counter(); Bb = nb_perm(Z, Y, pa, pb, perms, 1e-10, 30); tb.append(time.perf_counter() - t0)
res.update(numpy_s=tn, numpy_median=float(np.median(tn)), numba_s=tb, numba_median=float(np.median(tb)), max_abs_dbeta_numba_vs_numpy=float(np.abs(Bn - Bb).max()))
# scalar-fit parity for 50 permutations
d = max(np.abs(fit(X, Y[perms[i]], pairs)['beta'] - Bb[i]).max() for i in range(50)); res['numba_vs_scalar_fit_first50_max_dbeta'] = float(d)
# Rust
inp = f"{len(Y)} 2 {N} 20261125 50\n" + "\n".join(f"{int(a)} {float(b)!r} {float(c)!r} {float(e)!r}" for a, b, c, e in zip(yr, Y, X[:, 0], X[:, 1]))
rt = []
for r in range(3):
    t0 = time.perf_counter(); p = subprocess.run(['pimperm-rs/target/release/pimperm'], input=inp, capture_output=True, text=True, check=True, env={**os.environ, 'RAYON_NUM_THREADS': '4'}); rt.append(time.perf_counter() - t0)
L = p.stdout.strip().split('\n'); Br = np.array([list(map(float, l.split())) for l in L[:N]]); YP = [np.array(list(map(float, l.split()))) for l in L[N:]]
res['rust_wall_s_incl_io'] = rt; res['rust_median'] = float(np.median(rt)); res['rust_inner_stderr'] = p.stderr.strip()
res['rust_vs_scalar_fit_first50_max_dbeta'] = float(max(np.abs(fit(X, yp, pairs)['beta'] - Br[i]).max() for i, yp in enumerate(YP)))
res['bar_2s_numpy'] = res['numpy_median'] <= 2.0; res['bar_2s_numba'] = res['numba_median'] <= 2.0
best = min(res['numpy_median'], res['numba_median']); res['rust_speedup_vs_best_python'] = best / res['rust_median']
print(json.dumps(res, indent=1)); json.dump(res, open('bench_results.json', 'w'), indent=1)
