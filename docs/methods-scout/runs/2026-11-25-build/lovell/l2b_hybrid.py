"""L2 second implementation (addendum, after run 1 missed 3 s at 5,000 parts): BLAS GEMM per shift pair (s, n-s share one
product, C_{n-s} = C_s'), fused Numba count over the upper triangle with the same float expression as proprlite.
Same data, bars, pinning and parity checks as l2_bench.py."""
import os, sys, json, time, resource, numpy as np, numba as nb
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import proprlite as P
from l2_bench import synth, numpy_all, SMIN

@nb.njit(parallel=True, cache=True)
def _count(C, den, aobs, cnt, k, both):
    D = C.shape[0]
    for i in nb.prange(D - 1):
        for j in range(i + 1, D):
            if abs(2.0 * C[i, j] / k / den[i, j]) >= aobs[i, j]: cnt[i, j] += 1
            if both and abs(2.0 * C[j, i] / k / den[i, j]) >= aobs[i, j]: cnt[i, j] += 1

def hybrid_all(S, X):
    U = P.partial_increment(S, X); n, D = U.shape
    U = U - U.mean(0); v = (U * U).sum(0) / (n - 1)
    den = v[:, None] + v[None, :]
    obs = 2.0 * (U.T @ U) / (n - 1) / den; aobs = np.abs(obs)
    cnt = np.zeros((D, D), np.int32); C = np.empty((D, D)); UT = np.ascontiguousarray(U.T)
    shifts = list(range(SMIN, n - SMIN + 1)); done = set()
    for s in shifts:
        if s in done: continue
        partner = n - s; both = partner in shifts and partner != s
        np.matmul(UT, np.roll(U, s, axis=0), out=C)          # C[i,j] = cov_s(u_i, roll(u_j, s)); C[j,i] is shift n-s for (i,j)
        _count(C, den, aobs, cnt, float(n - 1), both); done.add(s); done.add(partner) if both else None
    nsh = len(shifts); iu = np.triu_indices(D, 1)
    r = obs[iu]; p = (1 + cnt[iu]) / (1 + nsh)
    return r, p, P.bh(p)

if __name__ == '__main__':
    import threadpoolctl
    out = {'prereg': 'runs/2026-11-25-build/PREREG.md L2 (addendum: second implementation after the run-1 miss)', 'cpus': '4 (taskset -c 0-3)'}
    with threadpoolctl.threadpool_limits(4):
        nb.set_num_threads(4)
        S, X = synth(500); r0, p0, q0 = numpy_all(S, X); r1, p1, q1 = hybrid_all(S, X)
        out['parity_D500_all_pairs'] = dict(max_abs_drho=float(np.max(np.abs(r1 - r0))), p_mismatches=int(np.sum(p1 != p0)), max_abs_dq=float(np.max(np.abs(q1 - q0))))
        U = P.partial_increment(S, X); rng = np.random.default_rng(1); iu = np.triu_indices(500, 1); pm = 0
        for t in rng.choice(len(r1), 200, replace=False):
            o, pp, _ = P.cyclic_shift_pvalue(U[:, iu[0][t]], U[:, iu[1][t]], smin=SMIN); pm += int(pp != p1[t])
        out['parity_vs_proprlite_200_pairs_p_mismatches'] = pm
        for D in [500, 5000]:
            S, X = synth(D); hybrid_all(*synth(50)); ts = []
            for _ in range(3):
                t0 = time.perf_counter(); hybrid_all(S, X); ts.append(time.perf_counter() - t0)
            out[f'D{D}'] = dict(pairs=D * (D - 1) // 2, runs_s=ts, median_s=float(np.median(ts)))
        out['peak_rss_gb'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024**2
    out['bars'] = dict(D500_lt_0p1s=out['D500']['median_s'] < 0.1, D5000_lt_3s=out['D5000']['median_s'] < 3, rss_lt_4gb=out['peak_rss_gb'] < 4)
    print(json.dumps(out, indent=1)); json.dump(out, open(os.path.join(HERE, 'l2b_results.json'), 'w'), indent=1)
