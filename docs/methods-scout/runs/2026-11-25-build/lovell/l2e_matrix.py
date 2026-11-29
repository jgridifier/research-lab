"""L2 fourth implementation (addendum): as l2c, but results are returned as D x D matrices (rho, p, BH q; the
library's pairwise_rho already returns a matrix), the fold and BH-by-counting run in one Numba pass, and below
1,000 parts the count runs in NumPy (Numba's per-call thread wake-up dominates at small D). Bars as l2_bench.py."""
import os, sys, json, time, resource, numpy as np, numba as nb
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import proprlite as P
from l2_bench import synth, numpy_all, SMIN
from l2c_fused import _count_full

@nb.njit(parallel=True, cache=True)
def _fold(cnt, nsh):
    """Symmetric fold in place over the upper triangle plus a per-row histogram (upper triangle only)."""
    D = cnt.shape[0]; H = np.zeros((D, nsh + 1), np.int64)
    for i in nb.prange(D):
        cnt[i, i] = -1
        for j in range(i + 1, D):
            c = cnt[i, j] + cnt[j, i]; cnt[i, j] = c; H[i, c] += 1
    for i in nb.prange(D):
        for j in range(i):
            cnt[i, j] = cnt[j, i]
    return cnt, H.sum(0)

@nb.njit(parallel=True, cache=True)
def _fill(C, qv, nsh):
    D = C.shape[0]; Pm = np.empty((D, D)); Qm = np.empty((D, D))
    for i in nb.prange(D):
        for j in range(D):
            c = C[i, j]
            if c < 0: Pm[i, j] = 0.0; Qm[i, j] = 0.0
            else: Pm[i, j] = (1 + c) / (1 + nsh); Qm[i, j] = qv[c]
    return Pm, Qm

def matrix_all(S, X):
    U = P.partial_increment(S, X); n, D = U.shape
    U = U - U.mean(0); v = (U * U).sum(0) / (n - 1)
    den = v[:, None] + v[None, :]
    R = 2.0 * (U.T @ U) / (n - 1) / den; aobs = np.abs(R)
    cnt = np.zeros((D, D), np.int32); C = np.empty((D, D)); UT = np.ascontiguousarray(U.T)
    shifts = list(range(SMIN, n - SMIN + 1)); nsh = len(shifts)
    half = [s for s in shifts if s < n - s]; assert all(s != n - s for s in shifts)  # n odd here (61 increments)
    k = float(n - 1)
    for s in half:
        np.matmul(UT, np.roll(U, s, axis=0), out=C)
        if D < 1000: cnt += (np.abs(2.0 * C / k / den) >= aobs)
        else: _count_full(C, den, aobs, cnt, k)
    Cc, hist = _fold(cnt, nsh)
    npair = D * (D - 1) // 2; assert hist.sum() == npair
    vals = (1 + np.arange(nsh + 1)) / (1 + nsh); rank = np.cumsum(hist)
    q = np.full(nsh + 1, np.inf); m = hist > 0; q[m] = vals[m] * npair / rank[m]
    q = np.minimum.accumulate(q[::-1])[::-1]; q = np.minimum(q, 1)
    Pm, Qm = _fill(Cc, q, nsh); np.fill_diagonal(R, 1.0)
    return R, Pm, Qm

if __name__ == '__main__':
    import threadpoolctl
    out = {'prereg': 'runs/2026-11-25-build/PREREG.md L2 (addendum: fourth implementation, matrix output; v2 fold with in-kernel histogram)', 'cpus': '4 (taskset -c 0-3)'}
    with threadpoolctl.threadpool_limits(4):
        nb.set_num_threads(4)
        for D in [500, 5000]:
            S, X = synth(D); r0, p0, q0 = numpy_all(S, X); R, Pm, Qm = matrix_all(S, X); iu = np.triu_indices(D, 1)
            out[f'parity_D{D}_all_pairs_vs_run1_numpy'] = dict(max_abs_drho=float(np.max(np.abs(R[iu] - r0))), p_mismatches=int(np.sum(Pm[iu] != p0)),
                max_abs_dq_vs_proprlite_bh=float(np.max(np.abs(Qm[iu] - q0))), symmetric=bool(np.array_equal(Pm, Pm.T) and np.array_equal(Qm, Qm.T)))
            del r0, p0, q0
        for D in [500, 5000]:
            S, X = synth(D); matrix_all(*synth(50)); ts = []
            for _ in range(3):
                t0 = time.perf_counter(); matrix_all(S, X); ts.append(time.perf_counter() - t0)
            out[f'D{D}'] = dict(pairs=D * (D - 1) // 2, runs_s=ts, median_s=float(np.median(ts)))
        out['peak_rss_gb'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024**2
    out['bars'] = dict(D500_lt_0p1s=out['D500']['median_s'] < 0.1, D5000_lt_3s=out['D5000']['median_s'] < 3, rss_lt_4gb=out['peak_rss_gb'] < 4)
    print(json.dumps(out, indent=1)); json.dump(out, open(os.path.join(HERE, 'l2e_results.json'), 'w'), indent=1)
