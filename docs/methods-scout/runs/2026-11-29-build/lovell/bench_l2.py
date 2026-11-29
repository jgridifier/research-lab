"""L2 (runs/2026-11-25-build/PREREG.md): backend benchmark for the proprlite pipeline. SYNTHETIC."""
import os, sys, json, time, resource, numpy as np
import proprlite as P
from numba import njit, prange
SMIN = 4
def synth(D, T=62, seed=20261125):
    rng = np.random.default_rng(seed)
    f = np.cumsum(rng.normal(0, .1, T)); load = rng.normal(1, .3, D)
    L = rng.normal(0, .3, (T, D)).cumsum(0) * .3 + np.outer(f, load) + rng.normal(0, .2, (T, D)) + rng.normal(0, 1, D)
    S = np.exp(L); X = f + rng.normal(0, .02, T)
    return S, X
def bh_np(p): return P.bh(p)
def numpy_counts(U, blk=1000):
    n, D = U.shape; v = (U ** 2).sum(0) / (n - 1)
    shifts = list(range(SMIN, n - SMIN + 1)); cnt = {}
    for a in range(0, D, blk):
        for b in range(a, D, blk):
            A = U[:, a:a+blk]; B = U[:, b:b+blk]
            M0 = A.T @ B; aM0 = np.abs(M0); c = np.zeros(M0.shape, np.int32)
            for s in shifts:
                c += (np.abs(A.T @ np.roll(B, s, 0)) >= aM0)
            cnt[(a, b)] = (M0, c)
    return v, shifts, cnt
def pipeline_numpy(S, X):
    U = P.partial_increment(S, X); n, D = U.shape
    v, shifts, cnt = numpy_counts(U)
    iu = np.triu_indices(D, 1); p = np.empty(len(iu[0])); rho = np.empty(len(iu[0]))
    # assemble upper-triangle vectors blockwise
    blk = 1000; off = 0
    # build flat via blocks in row-major order of triu indices
    Pm = np.empty((D, D), np.float32) if D <= 600 else None
    ps = []; rs = []
    for a in range(0, D, blk):
        for b in range(a, D, blk):
            M0, c = cnt[(a, b)]
            rr, cc = np.nonzero(np.triu(np.ones(M0.shape, bool), 1)) if a == b else np.nonzero(np.ones(M0.shape, bool))
            ps.append((1 + c[rr, cc]) / (1 + len(shifts))); rs.append(2 * M0[rr, cc] / (n - 1) / (v[a + rr] + v[b + cc]))
    p = np.concatenate(ps); q = bh_np(p)
    return U, np.concatenate(rs), p, q
@njit(parallel=True, cache=True)
def nb_counts(U2, n, D, smin):
    # U2: (2n, D) column-major-friendly doubled copy so roll = slice; returns upper-tri flat counts and cov0
    npairs = D * (D - 1) // 2
    cnt = np.zeros(npairs, np.int32); cov = np.zeros(npairs)
    nshift = n - 2 * smin + 1
    for i in prange(D - 1):
        base = i * D - i * (i + 1) // 2 - i - 1
        for j in range(i + 1, D):
            s0 = 0.0
            for t in range(n): s0 += U2[i, t] * U2[j, t]
            a0 = abs(s0); c = 0
            for s in range(smin, n - smin + 1):
                x = 0.0
                for t in range(n): x += U2[i, t] * U2[j, t + s]   # = roll(v, -s); symmetric set of shifts
                if abs(x) >= a0: c += 1
            cnt[base + j] = c; cov[base + j] = s0
    return cnt, cov
def pipeline_numba(S, X):
    U = P.partial_increment(S, X); n, D = U.shape
    U2 = np.ascontiguousarray(np.vstack([U, U]).T)
    cnt, cov = nb_counts(U2, n, D, SMIN)
    v = (U ** 2).sum(0) / (n - 1); iu = np.triu_indices(D, 1)
    rho = 2 * cov / (n - 1) / (v[iu[0]] + v[iu[1]]); p = (1 + cnt) / (1 + (n - 2 * SMIN + 1))
    return U, rho, p, P.bh(p)
def rss_gb(): return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6
if __name__ == "__main__":
    mode, D = sys.argv[1], int(sys.argv[2]); reps = 3 if D <= 500 else 2
    S, X = synth(D); f = {"numpy": pipeline_numpy, "numba": pipeline_numba}[mode]
    f(*synth(60))  # warm / compile
    ts = []
    for r in range(reps):
        t0 = time.perf_counter(); out = f(S, X); ts.append(time.perf_counter() - t0)
    res = dict(mode=mode, D=D, T=62, seconds=ts, median=float(np.median(ts)), peak_rss_gb=rss_gb())
    if D == 500:
        U, rho, p, q = out; n = U.shape[0]; iu = np.triu_indices(D, 1); rng = np.random.default_rng(1)
        pick = rng.choice(len(rho), 200, replace=False); dr = 0; same = 0
        for k in pick:
            i, j = iu[0][k], iu[1][k]
            o, pp, _ = P.cyclic_shift_pvalue(U[:, i], U[:, j], SMIN)
            dr = max(dr, abs(o - rho[k])); same += (abs(pp - p[k]) < 1e-15)
        res.update(max_abs_rho_diff=dr, p_identical=f"{same}/200")
    print(json.dumps(res)); json.dump(res, open(f"l2_{mode}_{D}.json", "w"))
