"""E speed (PREREG 2026-11-25): our NumPy EM vs Bovy's C (OpenMP 4 threads) vs astroML XDGMM; 200 fixed iterations,
D=5, K=6; n=1,800 and n=100,000 (ours and C only). SYNTHETIC. Pinned to 4 vCPU."""
import sys, json, time, numpy as np, threadpoolctl
sys.path.insert(0, '/workspace/scout-xd-1125/xdsrc/py'); from extreme_deconvolution import extreme_deconvolution as xdC
import xd_core as X
def synth(n, rng, D=5, K=6):
    m = rng.normal(0, 1, (K, D)); z = rng.integers(0, K, n); v = m[z] + 0.3 * rng.standard_normal((n, D))
    s = rng.uniform(0.1, 0.4, n); S = np.einsum('n,ab->nab', s**2, np.eye(D)); x = v + s[:, None] * rng.standard_normal((n, D)); return x, S
out = {'prereg': 'runs/2026-11-25-build/PREREG.md E', 'cpus': '4 (taskset -c 0-3)', 'iters': 200}
rng = np.random.default_rng(20261125); synth(1800, rng)  # burn one draw; NOT identical data to the interrupted original run (timing only)
with threadpoolctl.threadpool_limits(4):
    for n in [100000]:
        x, S = synth(n, rng); K, D = 6, 5
        a0 = np.ones(K) / K; m0 = x[rng.choice(n, K, replace=False)]; V0 = np.tile(np.eye(D), (K, 1, 1))
        dat = X.Data.from_masked(x, S, np.ones_like(x, bool)); r = {}
        ts = []
        for _ in range(1):
            t0 = time.perf_counter(); f = X.em(dat, a0, m0, V0, maxiter=200, fixed_iters=True); ts.append(time.perf_counter() - t0)
        r['ours_numpy'] = dict(runs_s=ts, median_s=float(np.median(ts)), avgll=f['avgll'])
        ts = []
        for _ in range(1):
            a, m, V = a0.copy(), m0.copy(), V0.copy(); t0 = time.perf_counter(); xdC(x, S, a, m, V, tol=1e-300, maxiter=200); ts.append(time.perf_counter() - t0)
        llC, _ = X.loglik(dat, a, m, V)
        r['bovy_C_openmp4'] = dict(runs_s=ts, median_s=float(np.median(ts)), avgll_at_C_params=llC / n, max_abs_dm_vs_ours=float(np.max(np.abs(m - f['m']))))
        if n <= 2000:
            from astroML.density_estimation import XDGMM
            ts = []
            for _ in range(1):
                g = XDGMM(K, max_iter=200, tol=0.0, random_state=0); t0 = time.perf_counter(); g.fit(x, S); ts.append(time.perf_counter() - t0)
            r['astroML_XDGMM'] = dict(runs_s=ts, median_s=float(np.median(ts)), note='own k-means init; timing only')
        out[f'n{n}'] = r; print(n, json.dumps(r), flush=True)
json.dump(out, open('e_speed_n100000.json', 'w'), indent=1)
