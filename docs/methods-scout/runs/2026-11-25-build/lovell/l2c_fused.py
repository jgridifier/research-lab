"""L2 third implementation (addendum): one BLAS GEMM per shift pair; a contiguous full-matrix count (the lower triangle
of C_s holds shift n-s for the transposed pair); counts folded cnt[i,j] + cnt[j,i]; BH by counting, exact, because
p takes only n_shifts + 1 distinct values. Bars, data, pinning as l2_bench.py."""
import os, sys, json, time, resource, numpy as np, numba as nb
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import proprlite as P
from l2_bench import synth, numpy_all, SMIN

@nb.njit(parallel=True, cache=True)
def _count_full(C, den, aobs, cnt, k):
    D = C.shape[0]
    for i in nb.prange(D):
        for j in range(D):
            if abs(2.0 * C[i, j] / k / den[i, j]) >= aobs[i, j]: cnt[i, j] += 1

def bh_counting(p):
    """Exact BH (same arithmetic as proprlite.bh: q = min_{j>=i} p_(j) n / j) using the few distinct p values."""
    n = len(p); vals, inv, cnts = np.unique(p, return_inverse=True, return_counts=True)
    rank = np.cumsum(cnts)                      # last rank of each tied group
    q = vals * n / rank; q = np.minimum.accumulate(q[::-1])[::-1]
    return np.minimum(q, 1)[inv]

def fused_all(S, X):
    U = P.partial_increment(S, X); n, D = U.shape
    U = U - U.mean(0); v = (U * U).sum(0) / (n - 1)
    den = v[:, None] + v[None, :]
    obs = 2.0 * (U.T @ U) / (n - 1) / den; aobs = np.abs(obs)
    cnt = np.zeros((D, D), np.int32); C = np.empty((D, D)); UT = np.ascontiguousarray(U.T)
    shifts = list(range(SMIN, n - SMIN + 1)); nsh = len(shifts)
    half = [s for s in shifts if s < n - s]; selfp = [s for s in shifts if s == n - s]
    assert set(half) | {n - s for s in half} | set(selfp) == set(shifts)
    for s in half:   # shift s in the upper triangle, shift n-s in the lower triangle
        np.matmul(UT, np.roll(U, s, axis=0), out=C); _count_full(C, den, aobs, cnt, float(n - 1))
    iu = np.triu_indices(D, 1)
    c = cnt[iu] + cnt.T[iu]
    for s in selfp:  # n even only: the self-paired shift counted once (upper triangle only)
        np.matmul(UT, np.roll(U, s, axis=0), out=C); c += (np.abs(2.0 * C[iu] / (n - 1) / den[iu]) >= aobs[iu])
    r = obs[iu]; p = (1 + c) / (1 + nsh)
    return r, p, bh_counting(p)

if __name__ == '__main__':
    import threadpoolctl
    out = {'prereg': 'runs/2026-11-25-build/PREREG.md L2 (addendum: third implementation)', 'cpus': '4 (taskset -c 0-3)'}
    with threadpoolctl.threadpool_limits(4):
        nb.set_num_threads(4)
        for D in [500, 5000]:
            S, X = synth(D); r0, p0, q0 = numpy_all(S, X); r1, p1, q1 = fused_all(S, X)
            out[f'parity_D{D}_all_pairs_vs_run1_numpy'] = dict(max_abs_drho=float(np.max(np.abs(r1 - r0))), p_mismatches=int(np.sum(p1 != p0)),
                                                               max_abs_dq_vs_proprlite_bh=float(np.max(np.abs(q1 - P.bh(p0)))))
        S, X = synth(500); r1, p1, _ = fused_all(S, X); U = P.partial_increment(S, X); rng = np.random.default_rng(1); iu = np.triu_indices(500, 1); pm = 0; dr = 0.0
        for t in rng.choice(len(r1), 200, replace=False):
            o, pp, _ = P.cyclic_shift_pvalue(U[:, iu[0][t]], U[:, iu[1][t]], smin=SMIN); pm += int(pp != p1[t]); dr = max(dr, abs(o - r1[t]))
        out['parity_vs_proprlite_200_pairs'] = dict(p_mismatches=pm, max_abs_drho=dr)
        for D in [500, 5000]:
            S, X = synth(D); fused_all(*synth(50)); ts = []
            for _ in range(3):
                t0 = time.perf_counter(); fused_all(S, X); ts.append(time.perf_counter() - t0)
            out[f'D{D}'] = dict(pairs=D * (D - 1) // 2, runs_s=ts, median_s=float(np.median(ts)))
        out['peak_rss_gb'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024**2
    out['bars'] = dict(D500_lt_0p1s=out['D500']['median_s'] < 0.1, D5000_lt_3s=out['D5000']['median_s'] < 3, rss_lt_4gb=out['peak_rss_gb'] < 4)
    print(json.dumps(out, indent=1)); json.dump(out, open(os.path.join(HERE, 'l2c_results.json'), 'w'), indent=1)
