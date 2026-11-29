"""Lovell #53 build step 2 (PREREG 2026-11-25 L2): backend benchmark for the full proprlite default pipeline.
partial_increment -> all-pairs rho -> exact two-sided cyclic-shift p (shifts smin..n-smin) -> BH. SYNTHETIC, seed 20261125."""
import os, sys, json, time, resource, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); import proprlite as P
SMIN = 4

def synth(D, T=62, seed=20261125):
    rng = np.random.default_rng(seed)
    f = np.cumsum(rng.normal(0, 0.05, T)); lam = rng.normal(1, 0.3, D)
    L = rng.normal(0, 1, D)[None] + np.cumsum(rng.normal(0, 0.08, (T, D)), 0) + np.outer(f, lam)
    S = np.exp(L); S /= S.sum(1, keepdims=True); X = f + rng.normal(0, 0.0, T)  # exact market proxy
    return S, X

def numpy_all(S, X):
    """Returns upper-triangle rho, p, q. For each shift, cov(u_i, roll(u_j, s)) for all pairs via one GEMM."""
    U = P.partial_increment(S, X); n, D = U.shape
    U = U - U.mean(0); v = (U * U).sum(0) / (n - 1)
    den = v[:, None] + v[None, :]
    obs = 2.0 * (U.T @ U) / (n - 1) / den; aobs = np.abs(obs)
    cnt = np.zeros((D, D), np.int32)
    tmp = np.empty((D, D))
    for s in range(SMIN, n - SMIN + 1):
        Ur = np.roll(U, s, axis=0)   # roll of a centred column stays centred
        np.matmul(U.T, Ur, out=tmp); tmp *= 2.0 / (n - 1); tmp /= den
        np.abs(tmp, out=tmp); cnt += (tmp >= aobs)
    nsh = n - 2 * SMIN + 1
    iu = np.triu_indices(D, 1)
    r = obs[iu]; p = (1 + cnt[iu]) / (1 + nsh)
    return r, p, P.bh(p)

def numba_all(S, X):
    import numba as nb
    U = P.partial_increment(S, X)
    r, p = _nb_kernel(np.ascontiguousarray(U))
    return r, p, P.bh(p)

def _make_nb():
    import numba as nb
    @nb.njit(parallel=True, fastmath=False, cache=True)
    def k(U):
        n, D = U.shape; Uc = U.copy()
        for j in range(D):
            mu = 0.0
            for t in range(n): mu += Uc[t, j]
            mu /= n
            for t in range(n): Uc[t, j] -= mu
        v = np.zeros(D)
        for j in range(D):
            s = 0.0
            for t in range(n): s += Uc[t, j] * Uc[t, j]
            v[j] = s / (n - 1)
        npair = D * (D - 1) // 2; R = np.empty(npair); Pv = np.empty(npair)
        nsh = n - 2 * 4 + 1
        for i in nb.prange(D - 1):
            base = i * D - i * (i + 1) // 2
            for j in range(i + 1, D):
                den = v[i] + v[j]; c = 0.0
                for t in range(n): c += Uc[t, i] * Uc[t, j]
                o = 2.0 * c / (n - 1) / den; ao = abs(o); cnt = 0
                for s in range(4, n - 4 + 1):
                    c = 0.0
                    for t in range(n):
                        tt = t - s
                        if tt < 0: tt += n
                        c += Uc[t, i] * Uc[tt, j]
                    if abs(2.0 * c / (n - 1) / den) >= ao: cnt += 1
                idx = base + (j - i - 1); R[idx] = o; Pv[idx] = (1 + cnt) / (1 + nsh)
        return R, Pv
    return k

if __name__ == '__main__':
    import threadpoolctl
    out = {'prereg': 'runs/2026-11-25-build/PREREG.md L2', 'data': 'SYNTHETIC log-normal composition, one market factor, exact proxy, seed 20261125', 'cpus': '4 (taskset -c 0-3)'}
    _nb_kernel = _make_nb()
    with threadpoolctl.threadpool_limits(4):
        # parity at D=500
        S, X = synth(500); r, p, q = numpy_all(S, X); U = P.partial_increment(S, X)
        rng = np.random.default_rng(1); iu = np.triu_indices(500, 1); pick = rng.choice(len(r), 200, replace=False)
        dr = 0.0; pmis = 0
        for t in pick:
            i, j = iu[0][t], iu[1][t]; o, pp, _ = P.cyclic_shift_pvalue(U[:, i], U[:, j], smin=SMIN)
            dr = max(dr, abs(o - r[t])); pmis += int(abs(pp - p[t]) > 1e-12)
        rn, pn, _ = numba_all(S, X)
        out['parity'] = dict(pairs_checked=200, max_abs_drho_numpy_vs_proprlite=dr, p_mismatches_numpy=pmis,
                             max_abs_drho_numba_vs_numpy=float(np.max(np.abs(rn - r))), p_mismatches_numba_vs_numpy=int(np.sum(np.abs(pn - p) > 1e-12)))
        for D in [500, 5000]:
            S, X = synth(D); res = {}
            for name, fn in [('numpy_blas', numpy_all), ('numba', numba_all)]:
                fn(*synth(50)); ts = []
                for _ in range(3):
                    t0 = time.perf_counter(); fn(S, X); ts.append(time.perf_counter() - t0)
                res[name] = dict(runs_s=ts, median_s=float(np.median(ts)))
            out[f'D{D}'] = dict(pairs=D * (D - 1) // 2, **res)
        out['peak_rss_gb'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024**2
    print(json.dumps(out, indent=1)); json.dump(out, open(os.path.join(os.path.dirname(__file__), 'l2_results.json'), 'w'), indent=1)
