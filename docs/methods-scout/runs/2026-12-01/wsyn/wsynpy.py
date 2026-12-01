"""Minimal NumPy translation of wsyn 1.0.4 (R, CRAN; Reuman, Anderson, Walter, Zhao, Sheppard; GPL-3):
wt / warray / wpmf / wmf / cleandat(clev=3) and AAFT surrogates (independent phases).
Written by translating the package's R functions, so this file is distributed under GPL-3 like its source.
Research prototype for the 2026-12-01 methods-scout run; parity vs R in out/parity.json."""
import numpy as np

def cleandat3(X, times=None):
    X = np.atleast_2d(np.asarray(X, float)); n = X.shape[1]
    t = np.arange(1, n + 1, dtype=float) if times is None else np.asarray(times, float)
    A = np.column_stack([np.ones(n), t])
    beta, *_ = np.linalg.lstsq(A, X.T, rcond=None)
    R = X - (A @ beta).T
    return R / R.std(axis=1, ddof=1, keepdims=True)

def _scales(n, scale_min=2, scale_max_input=None, sigma=1.05, f0=1):
    smax = n if scale_max_input is None else scale_max_input
    smin, smax = f0 * scale_min, f0 * smax
    m_max = int(np.floor(np.log(smax / smin) / np.log(sigma))) + 1
    s2 = smin * sigma ** np.arange(m_max + 1)
    margin2 = np.ceil(np.sqrt(-(2 * s2 * s2) * np.log(0.5))).astype(int)
    m_last = int(np.max(np.where(margin2 < 0.5 * n)[0]))  # 0-based
    return s2, margin2, m_last

def warray(X, scale_min=2, scale_max_input=None, sigma=1.05, f0=1):
    """Returns complex array (n_loc, n_time, n_scale) with NaN outside the valid margin, and timescales."""
    X = np.atleast_2d(np.asarray(X, float)); nloc, n = X.shape
    s2, margin2, m_last = _scales(n, scale_min, scale_max_input, sigma, f0)
    wavsize = int(np.ceil(np.sqrt(-(2 * s2[m_last] ** 2) * np.log(0.001))))
    L = n + 2 * wavsize
    Y = np.fft.fft(np.concatenate([X, np.zeros((nloc, 2 * wavsize))], axis=1), axis=1)
    k = np.arange(L)
    freqs = k / L
    freqs2 = np.concatenate([np.arange(0, L // 2 + 1), np.arange(-(int(np.ceil(L / 2)) - 1), 0)]) / L
    nsc = len(s2) if scale_max_input is not None else m_last + 1
    out = np.full((nloc, n, nsc), np.nan + 1j * np.nan)
    sc = s2[:m_last + 1][:, None]
    XX = (2 * np.pi * sc) ** 0.5 * (np.exp(-sc ** 2 * (2 * np.pi * (freqs - f0 / sc)) ** 2 / 2)
         - np.exp(-sc ** 2 * (2 * np.pi * freqs2) ** 2 / 2) * np.exp(-0.5 * (2 * np.pi * f0) ** 2)) \
         * np.exp(-1j * 2 * np.pi * wavsize * freqs)
    con = np.fft.ifft(Y[:, None, :] * XX[None, :, :], axis=2)  # (nloc, nsc, L)
    for st in range(m_last + 1):
        mg = margin2[st]
        out[:, mg:n - mg, st] = con[:, st, wavsize + mg:n + wavsize - mg]
    ts = (s2 if scale_max_input is not None else s2[:m_last + 1]) / f0
    return out, ts

def wpmf(X, **kw):
    W, ts = warray(X, **kw)
    P = W / np.abs(W)
    with np.errstate(invalid='ignore'):
        v = np.nanmean(P, axis=0) if np.isnan(P).any() else P.mean(axis=0)
    return v, ts

def wmf(X, **kw):
    W, ts = warray(X, **kw)
    d = np.sqrt(np.nanmean(np.abs(W) ** 2, axis=(0, 1)))
    return np.nanmean(W / d[None, None, :], axis=0), ts

def aaft(X, rng):
    """AAFT surrogate with independent phase randomisation per row (syncpres=False)."""
    X = np.atleast_2d(X); nloc, n = X.shape
    nq = __import__('scipy.stats', fromlist=['norm']).norm.ppf(np.arange(1, n + 1) / (n + 1))
    rk = np.argsort(np.argsort(X + 1e-12 * rng.standard_normal(X.shape), axis=1), axis=1)
    G = nq[rk]
    F = np.fft.fft(G, axis=1)
    ph = np.angle(np.fft.fft(rng.standard_normal((nloc, n)), axis=1))
    S = np.real(np.fft.ifft(np.abs(F) * np.exp(1j * (np.angle(F) + ph)), axis=1))
    srk = np.argsort(np.argsort(S, axis=1), axis=1)
    Xs = np.sort(X, axis=1)
    return np.take_along_axis(Xs, srk, axis=1)

def band_mean_mag(v, ts, band):
    m = (ts >= band[0]) & (ts <= band[1])
    return float(np.nanmean(np.abs(v[:, m])))

class FastWPMF:
    """Precomputes the Morlet filter bank for a fixed length; returns band-averaged time-mean |wpmf| quickly.
    Same numbers as wpmf() (validated in parity.py), restricted to the requested scale indices."""
    def __init__(self, n, scale_min=2, scale_max_input=156, sigma=1.05, f0=1, keep=None):
        s2, margin2, m_last = _scales(n, scale_min, scale_max_input, sigma, f0)
        self.n = n; self.ts = s2 / f0; self.margin2 = margin2; self.m_last = m_last
        wavsize = int(np.ceil(np.sqrt(-(2 * s2[m_last] ** 2) * np.log(0.001))))
        L = n + 2 * wavsize; self.L = L; self.wavsize = wavsize
        freqs = np.arange(L) / L
        freqs2 = np.concatenate([np.arange(0, L // 2 + 1), np.arange(-(int(np.ceil(L / 2)) - 1), 0)]) / L
        idx = np.arange(m_last + 1) if keep is None else np.array([i for i in keep if i <= m_last])
        self.idx = idx
        sc = s2[idx][:, None]
        self.XX = (2 * np.pi * sc) ** 0.5 * (np.exp(-sc ** 2 * (2 * np.pi * (freqs - f0 / sc)) ** 2 / 2)
                  - np.exp(-sc ** 2 * (2 * np.pi * freqs2) ** 2 / 2) * np.exp(-0.5 * (2 * np.pi * f0) ** 2)) \
                  * np.exp(-1j * 2 * np.pi * wavsize * freqs)
    def values(self, X):
        import scipy.fft as sf
        X = np.atleast_2d(X); nloc, n = X.shape
        Y = sf.fft(np.concatenate([X, np.zeros((nloc, self.L - n))], axis=1), axis=1, workers=4)
        con = sf.ifft(Y[:, None, :] * self.XX[None], axis=2, workers=4)
        out = np.full((n, len(self.idx)), np.nan + 0j)
        for j, st in enumerate(self.idx):
            mg = self.margin2[st]
            c = con[:, j, self.wavsize + mg:n + self.wavsize - mg]
            out[mg:n - mg, j] = (c / np.abs(c)).mean(axis=0)
        return out
    def band_stat(self, X, band, t_mask=None):
        v = self.values(X)
        m = (self.ts[self.idx] >= band[0]) & (self.ts[self.idx] <= band[1])
        a = np.abs(v[:, m])
        if t_mask is not None: a = a[t_mask]
        return float(np.nanmean(a))
