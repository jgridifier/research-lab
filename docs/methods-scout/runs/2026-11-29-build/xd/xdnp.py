"""Independent XD (Bovy, Hogg & Roweis 2011) EM in NumPy (reference) and Numba (fast E-step). Written from the paper's update equations.
Data convention (same as Bovy's C package): ydata (n,dy), ycovar (n,dy,dy), projection R (n,dy,dx).
Missing dimension of point i: R row = 0, y = 0, noise row/col = 0 with unit diagonal (contributes a constant -0.5*log(2*pi) to log-likelihood)."""
import numpy as np
from numba import njit, prange
LOG2PI = np.log(2 * np.pi)

def estep_numpy(y, S, R, amp, mean, cov):
    n, dy = y.shape; K, dx = mean.shape
    ll = np.empty((n, K)); b = np.empty((n, K, dx)); B = np.empty((n, K, dx, dx))
    for j in range(K):
        RV = R @ cov[j]                                  # (n,dy,dx)
        RVt = RV.transpose(0, 2, 1)
        T = RV @ R.transpose(0, 2, 1) + S                # (n,dy,dy)
        d = y - R @ mean[j]
        Ti = np.linalg.inv(T); sign, ld = np.linalg.slogdet(T)
        Td = (Ti @ d[:, :, None])[:, :, 0]
        ll[:, j] = np.log(amp[j]) - 0.5 * (dy * LOG2PI + ld + (d * Td).sum(1))
        b[:, j] = mean[j] + (RVt @ Td[:, :, None])[:, :, 0]
        B[:, j] = cov[j] - RVt @ (Ti @ RV)
    m = ll.max(1, keepdims=True); lse = m[:, 0] + np.log(np.exp(ll - m).sum(1))
    return np.exp(ll - lse[:, None]), b, B, lse

@njit(parallel=True, cache=True)
def _estep_nb(y, S, R, amp, mean, cov, q, b, B, lse):
    n, dy = y.shape; K, dx = mean.shape
    for i in prange(n):
        ll = np.empty(K)
        for j in range(K):
            RV = R[i] @ cov[j]; T = RV @ R[i].T + S[i]
            d = y[i] - R[i] @ mean[j]
            Ti = np.linalg.inv(T); sgn, ld = np.linalg.slogdet(T)
            Td = Ti @ d
            ll[j] = np.log(amp[j]) - 0.5 * (dy * 1.8378770664093453 + ld + d @ Td)
            b[i, j] = mean[j] + RV.T @ Td
            B[i, j] = cov[j] - RV.T @ Ti @ RV
        m = ll.max(); s = 0.0
        for j in range(K): s += np.exp(ll[j] - m)
        lse[i] = m + np.log(s)
        for j in range(K): q[i, j] = np.exp(ll[j] - lse[i])

def estep(y, S, R, amp, mean, cov, backend="numpy"):
    if backend == "numpy": return estep_numpy(y, S, R, amp, mean, cov)
    n = len(y); K, dx = mean.shape
    q = np.empty((n, K)); b = np.empty((n, K, dx)); B = np.empty((n, K, dx, dx)); lse = np.empty(n)
    _estep_nb(y, S, R, amp, mean, cov, q, b, B, lse); return q, b, B, lse

def mstep(q, b, B, w):
    n, K = q.shape; dx = b.shape[2]
    sq = q.sum(0); amp = sq / n
    mean = np.einsum('nk,nkd->kd', q, b) / sq[:, None]
    dlt = b - mean[None]
    qd = q[:, :, None] * dlt
    cov = (np.einsum('nkd,nke->kde', qd, dlt, optimize=True) + np.einsum('nk,nkde->kde', q, B)) / sq[:, None, None]
    cov = 0.5 * (cov + cov.transpose(0, 2, 1)) + w * np.eye(dx)[None]   # symmetrise: asymmetric round-off otherwise grows ~1.4x per iteration
    return amp, mean, cov

def xd_fit(y, S, R, amp, mean, cov, w=1e-6, tol=1e-7, maxiter=2000, backend="numpy", fixed_iters=None):
    amp, mean, cov = amp.copy(), mean.copy(), cov.copy(); prev = -np.inf; n = len(y)
    it = 0
    while True:
        q, b, B, lse = estep(y, S, R, amp, mean, cov, backend); L = lse.mean()
        if fixed_iters is None and it > 0 and abs(L - prev) < tol * abs(prev): break
        if (fixed_iters is not None and it >= fixed_iters) or (fixed_iters is None and it >= maxiter): break
        amp, mean, cov = mstep(q, b, B, w); prev = L; it += 1
    q, b, B, lse = estep(y, S, R, amp, mean, cov, backend)
    return dict(amp=amp, mean=mean, cov=cov, loglik=float(lse.mean()), iters=it, q=q)

def n_params(K, D): return (K - 1) + K * D + K * D * (D + 1) // 2
def bic(L_total, K, D, n): return -2 * L_total + n_params(K, D) * np.log(n)
