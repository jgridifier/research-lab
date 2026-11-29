"""pim #63 build step 2 (PREREG 2026-11-25 P2): backend benchmark, 10,000 within-year permutation refits of the joint
logit PIM (360 rows, 5,017 pairs). Panel: q3_pim_panel.csv rows oracle.json['perm_rows'] (2026-11-17)."""
import os, sys, json, time, subprocess, numpy as np, pandas as pd, numba as nb
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from pimfast import within_pairs, perm_fit, fit
PANEL = os.path.join(HERE, '../../2026-11-17/statis/q3_pim_panel.csv'); ORACLE = '/workspace/ms-1117/pim2/oracle.json'
P0 = pd.read_csv(PANEL); O = json.load(open(ORACLE)); D = P0.iloc[O['perm_rows']]
D = D.iloc[np.argsort(D.year.values, kind='stable')]
X = D[['drawdown', 'income_pretax_net_rate']].values.astype(float); Y = D.payout_rwa.values.astype(float); yr = D.year.values
NPERM, SEED = 10000, 20261125

def gen_perms(Y, year, nperm, seed, chunk=2000):
    """Exactly perm_fit's draw sequence -> (nperm, n) permuted Y."""
    rng = np.random.default_rng(seed); blocks = [np.flatnonzero(year == y) for y in np.unique(year)]; out = np.empty((nperm, len(Y)))
    for s in range(0, nperm, chunk):
        m = min(chunk, nperm - s); Yp = np.repeat(Y[None, :], m, 0)
        for ix in blocks: Yp[:, ix] = np.take_along_axis(Yp[:, ix], rng.random((m, len(ix))).argsort(1), 1)
        out[s:s + m] = Yp
    return out

@nb.njit(parallel=True, cache=True)
def nb_fit_all(Yp, Z, pi, pj, tol, maxit):
    nperm = Yp.shape[0]; npair = Z.shape[0]; out = np.empty((nperm, 2))
    for r in nb.prange(nperm):
        b0 = 0.0; b1 = 0.0
        I = np.empty(npair)
        for q in range(npair):
            u = Yp[r, pi[q]]; w = Yp[r, pj[q]]
            I[q] = 1.0 if u < w else (0.5 if u == w else 0.0)
        for it in range(maxit):
            g0 = 0.0; g1 = 0.0; h00 = 0.0; h01 = 0.0; h11 = 0.0
            for q in range(npair):
                z0 = Z[q, 0]; z1 = Z[q, 1]; p = 1.0 / (1.0 + np.exp(-(z0 * b0 + z1 * b1))); ww = p * (1.0 - p); e = I[q] - p
                g0 += z0 * e; g1 += z1 * e; h00 += ww * z0 * z0; h01 += ww * z0 * z1; h11 += ww * z1 * z1
            det = h00 * h11 - h01 * h01; d0 = (h11 * g0 - h01 * g1) / det; d1 = (h00 * g1 - h01 * g0) / det
            b0 += d0; b1 += d1
            if max(abs(g0), abs(g1)) < tol: break
        out[r, 0] = b0; out[r, 1] = b1
    return out

def numba_path(seed):
    pairs = within_pairs(yr); Z = np.ascontiguousarray(X[pairs[:, 1]] - X[pairs[:, 0]])
    Yp = gen_perms(Y, yr, NPERM, seed)
    return nb_fit_all(Yp, Z, pairs[:, 0].copy(), pairs[:, 1].copy(), 1e-10, 50), Yp

if __name__ == '__main__':
    import threadpoolctl
    res = {'prereg': 'runs/2026-11-25-build/PREREG.md P2', 'n': len(Y), 'pairs': int(len(within_pairs(yr))), 'nperm': NPERM, 'cpus': '4 (taskset -c 0-3)'}
    with threadpoolctl.threadpool_limits(4):
        nb.set_num_threads(4); numba_path(1)  # compile + warm
        perm_fit(X, Y, yr, 200, seed=1)
        Bn, _ = perm_fit(X, Y, yr, NPERM, seed=SEED); Bb, Yp = numba_path(SEED)
        res['parity_numba_vs_numpy_max_dbeta'] = float(np.max(np.abs(Bn - Bb)))
        pairs = within_pairs(yr)
        res['parity_numba_vs_scalar_fit_first50'] = float(max(np.max(np.abs(fit(X, Yp[i], pairs)['beta'] - Bb[i])) for i in range(50)))
        t = {}
        for name, fn in [('numpy_batched', lambda s: perm_fit(X, Y, yr, NPERM, seed=s)), ('numba', numba_path)]:
            ts = []
            for r in range(3):
                t0 = time.perf_counter(); fn(SEED + r); ts.append(time.perf_counter() - t0)
            t[name] = dict(runs_s=ts, median_s=float(np.median(ts)))
    # Rust
    exe = os.path.join(HERE, 'pimperm-rs/target/release/pimperm')
    inp = f"{len(Y)} 2 {NPERM} {SEED} 50\n" + "\n".join(f"{int(a)} {float(b)!r} {float(c)!r} {float(d)!r}" for a, b, c, d in zip(yr, Y, X[:, 0], X[:, 1]))
    ts = []; env = dict(os.environ, RAYON_NUM_THREADS='4')
    for r in range(3):
        t0 = time.perf_counter(); pr = subprocess.run(['taskset', '-c', '0-3', exe], input=inp, capture_output=True, text=True, check=True, env=env); ts.append(time.perf_counter() - t0)
    L = pr.stdout.strip().split('\n'); BR = np.array([list(map(float, l.split())) for l in L[:NPERM]]); YR = [np.array(list(map(float, l.split()))) for l in L[NPERM:]]
    res['parity_rust_vs_scalar_fit_first50'] = float(max(np.max(np.abs(fit(X, y, pairs)['beta'] - BR[i])) for i, y in enumerate(YR)))
    t['rust_rayon'] = dict(runs_s=ts, median_s=float(np.median(ts)), inner=pr.stderr.strip())
    res['timings'] = t; res['pim_R_s_extrap'] = O['pim_sec_20perm'][0] / 20 * NPERM
    best_py = min(t['numpy_batched']['median_s'], t['numba']['median_s'])
    res['best_python_s'] = best_py; res['rust_speedup_vs_best_python'] = best_py / t['rust_rayon']['median_s']
    res['bar_2s_pass'] = {k: v['median_s'] <= 2.0 for k, v in t.items()}
    res['keep_rust'] = res['rust_speedup_vs_best_python'] >= 5
    res['perm_sd_beta_numba'] = Bb.std(0, ddof=1).tolist(); res['perm_sd_beta_numpy'] = Bn.std(0, ddof=1).tolist()
    print(json.dumps(res, indent=1)); json.dump(res, open(os.path.join(HERE, 'bench_results.json'), 'w'), indent=1)
