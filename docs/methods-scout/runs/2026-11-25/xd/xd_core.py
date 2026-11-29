"""Extreme deconvolution (Bovy, Hogg & Roweis 2011, AOAS 5(2B) 1657-1677), independent NumPy implementation.
2026-11-25 methods scout (research-lab, Q2). Oracle: Bovy's C library (jobovy/extreme-deconvolution, BSD-3).

Model: x_i = R_i v_i + noise_i, noise_i ~ N(0, S_i); v_i ~ sum_j a_j N(m_j, V_j).
Each point may have its own dimension d_i (rows of R_i) -> missing dims handled exactly by projection.
EM (paper Sec. 2): T_ij = R_i V_j R_i' + S_i; q_ij ∝ a_j N(x_i | R_i m_j, T_ij);
  b_ij = m_j + V_j R_i' T_ij^-1 (x_i - R_i m_j);  B_ij = V_j - V_j R_i' T_ij^-1 R_i V_j;
  a_j = mean_i q_ij;  m_j = sum_i q_ij b_ij / q_j;  V_j = [sum_i q_ij((m_j-b_ij)(m_j-b_ij)' + B_ij) + w I] / (q_j + [w>0]).
"""
import numpy as np
from scipy.special import logsumexp

LOG2PI = np.log(2 * np.pi)


class Data:
    """Points grouped by observed dimension. X: list of 1-D arrays; S: list of (d_i,d_i); R: list of (d_i,D)."""
    def __init__(self, X, S, R, D):
        self.D = D; self.n = len(X); self.groups = []
        dims = np.array([len(x) for x in X])
        for d in np.unique(dims):
            ix = np.flatnonzero(dims == d)
            self.groups.append(dict(ix=ix, x=np.stack([X[i] for i in ix]), S=np.stack([S[i] for i in ix]),
                                    R=np.stack([R[i] for i in ix]), d=int(d)))

    @classmethod
    def from_masked(cls, Xfull, Sfull, mask):
        """Xfull (n,D) with NaN or anything where mask False; Sfull (n,D,D); mask (n,D) bool observed."""
        n, D = Xfull.shape; X, S, R = [], [], []; I = np.eye(D)
        for i in range(n):
            o = np.flatnonzero(mask[i]); X.append(Xfull[i, o]); S.append(Sfull[i][np.ix_(o, o)]); R.append(I[o])
        return cls(X, S, R, D)


def _estep(data, a, m, V, want_moments=True):
    K, D = m.shape; n = data.n
    logq = np.empty((n, K)); out = []
    for g in data.groups:
        x, S, R = g['x'], g['S'], g['R']; ng, d = x.shape
        VRt = np.einsum('kab,ncb->nkac', V, R)                       # (ng,K,D,d)  V_j R_i'
        T = np.einsum('nca,nkab->nkcb', R, VRt) + S[:, None]          # (ng,K,d,d)
        L = np.linalg.cholesky(T)
        r = x[:, None, :] - np.einsum('nca,ka->nkc', R, m)            # (ng,K,d)
        Tinv_r = np.linalg.solve(T, r[..., None])[..., 0]
        logdet = 2 * np.log(np.diagonal(L, axis1=2, axis2=3)).sum(-1)
        logq[g['ix']] = np.log(a)[None] - 0.5 * (d * LOG2PI + logdet + (r * Tinv_r).sum(-1))
        if want_moments:
            b = m[None] + np.einsum('nkac,nkc->nka', VRt, Tinv_r)
            TinvRV = np.linalg.solve(T, np.swapaxes(VRt, 2, 3))           # (ng,K,d,D)
            B = V[None] - np.einsum('nkac,nkcb->nkab', VRt, TinvRV)
            out.append((g['ix'], b, B))
    ll = logsumexp(logq, axis=1)
    return ll, logq - ll[:, None], out


def em(data, a, m, V, maxiter=2000, tol=1e-7, w=0.0, fixed_iters=False, verbose=False):
    a, m, V = np.array(a, float), np.array(m, float), np.array(V, float); K, D = m.shape; n = data.n
    prev = -np.inf; hist = []
    for it in range(maxiter):
        ll, logr, mom = _estep(data, a, m, V)
        avg = ll.mean(); hist.append(avg)
        if not fixed_iters and it > 0 and abs(avg - prev) < tol * abs(avg) + 1e-300: break
        prev = avg
        r = np.exp(logr); q = r.sum(0)
        sb = np.zeros((K, D)); sbb = np.zeros((K, D, D))
        for ix, b, B in mom:
            rr = r[ix]
            sb += np.einsum('nk,nka->ka', rr, b)
            sbb += np.einsum('nk,nka,nkb->kab', rr, b, b) + np.einsum('nk,nkab->kab', rr, B)
        mnew = sb / q[:, None]
        Vnew = sbb - q[:, None, None] * np.einsum('ka,kb->kab', mnew, mnew)
        if w > 0: Vnew = (Vnew + w * np.eye(D)[None]) / (q + 1.0)[:, None, None]
        else: Vnew = Vnew / q[:, None, None]
        a, m, V = q / n, mnew, 0.5 * (Vnew + np.swapaxes(Vnew, 1, 2))
    ll, logr, _ = _estep(data, a, m, V, want_moments=False)
    return dict(a=a, m=m, V=V, avgll=float(ll.mean()), ll=float(ll.sum()), resp=np.exp(logr), iters=it + 1, hist=hist)


def loglik(data, a, m, V):
    ll, logr, _ = _estep(data, a, m, V, want_moments=False); return float(ll.sum()), np.exp(logr)


def posterior(data, a, m, V):
    """Per-point posterior of v_i (deconvolved): mixture over j of N(b_ij, B_ij) with weights q_ij. Returns mean, cov."""
    ll, logr, mom = _estep(data, a, m, V); r = np.exp(logr); K, D = m.shape
    mean = np.zeros((data.n, D)); cov = np.zeros((data.n, D, D))
    for ix, b, B in mom:
        rr = r[ix]; mu = np.einsum('nk,nka->na', rr, b); mean[ix] = mu
        cov[ix] = np.einsum('nk,nkab->nab', rr, B + np.einsum('nka,nkb->nkab', b, b)) - np.einsum('na,nb->nab', mu, mu)
    return mean, cov, r


def nparams(K, D):
    return (K - 1) + K * D + K * D * (D + 1) // 2


def init_kmeanspp(Xc, K, rng, Sbar):
    """k-means++ seeds on complete cases; V_j = within-cluster cov minus mean noise, floored."""
    from sklearn.cluster import KMeans
    km = KMeans(K, n_init=1, random_state=int(rng.integers(2**31))).fit(Xc)
    m = km.cluster_centers_; D = Xc.shape[1]; V = np.empty((K, D, D)); a = np.empty(K)
    tot = np.cov(Xc, rowvar=False)
    for j in range(K):
        Z = Xc[km.labels_ == j]; a[j] = max(len(Z), 1)
        C = np.cov(Z, rowvar=False) if len(Z) > D + 1 else tot
        ev, U = np.linalg.eigh(C - Sbar); ev = np.maximum(ev, 1e-4 * np.trace(tot) / D)
        V[j] = (U * ev) @ U.T
    return a / a.sum(), m, V


def fit_best(data, Xc, K, Sbar, seeds, **kw):
    best = None
    for s in seeds:
        rng = np.random.default_rng(s); a, m, V = init_kmeanspp(Xc, K, rng, Sbar)
        f = em(data, a, m, V, **kw)
        if best is None or f['ll'] > best['ll']: best = f
    best['bic'] = -2 * best['ll'] + nparams(K, data.D) * np.log(data.n)
    return best
