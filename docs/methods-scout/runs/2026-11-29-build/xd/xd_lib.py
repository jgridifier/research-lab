"""Shared helpers for the 2026-11-29 XD scout (SYNTHETIC mock ZBB books only). See runs/2026-11-25-build/PREREG.md."""
import os, sys, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '2026-11-23-build', 'ebnm'))
import xdnp
from sklearn.mixture import GaussianMixture
from sklearn.cluster import KMeans
DATA = {"1113": "/workspace/scout/1113/data", "1123": "/workspace/scout/1123-build/data"}
BOOKS = ["Corning", "MorganStanley"]

def load(seed, book):
    d = DATA[seed]; F = pd.read_csv(f"{d}/{book}_mock_features.csv"); L = pd.read_csv(f"{d}/{book}_mock_KEY_labels.csv")
    T = pd.read_csv(f"{d}/{book}_mock_KEY_true_levels.csv")
    ycols = [c for c in F.columns if c.startswith("y") and c[1:].isdigit()]; years = [int(c[1:]) for c in ycols]
    Y = F[ycols].values.astype(float)                     # log actual, NaN missing
    tl = T.pivot(index="program_id", columns="fiscal_year", values="true_usd").reindex(F.program_id)
    Ytrue = np.log(tl[years].values.astype(float))
    return dict(F=F, L=L.set_index("program_id").reindex(F.program_id).reset_index(), years=years, Y=Y, Ytrue=Ytrue, sigma=F.sigma.values.astype(float), book=book, seed=seed)

def changes(Y): return np.diff(Y, axis=1)          # NaN when either end missing

def build_xd(dX, sigma):
    """dX (n,D) changes with NaN; sigma (n,) -> y, S, R in the C-package zero-row convention."""
    n, D = dX.shape; obs = ~np.isnan(dX); y = np.where(obs, dX, 0.0)
    S = np.zeros((n, D, D)); R = np.zeros((n, D, D))
    for t in range(D):
        S[:, t, t] = 2 * sigma ** 2
        if t + 1 < D: S[:, t, t + 1] = S[:, t + 1, t] = -sigma ** 2
    for t in range(D):
        m = ~obs[:, t]; S[m, t, :] = 0; S[m, :, t] = 0; S[m, t, t] = 1.0; R[obs[:, t], t, t] = 1.0
    # an off-diagonal -sigma^2 survives only where both changes observed (set to 0 above otherwise)
    return y, S, R, obs

def init_params(dX_cc, K, rng):
    from sklearn.cluster import KMeans
    km = KMeans(K, init="k-means++", n_init=1, random_state=int(rng.integers(1 << 30))).fit(dX_cc)
    D = dX_cc.shape[1]; amp = np.bincount(km.labels_, minlength=K) / len(dX_cc); amp = np.maximum(amp, 1e-3); amp /= amp.sum()
    cov = np.array([np.cov(dX_cc[km.labels_ == k].T) + 1e-3 * np.eye(D) if (km.labels_ == k).sum() > D else np.cov(dX_cc.T) for k in range(K)])
    return amp, km.cluster_centers_.copy(), cov

def fit_xd(dX, sigma, K, starts=5, seed0=20261125, tol=1e-7, maxiter=2000, w=1e-6):
    y, S, R, obs = build_xd(dX, sigma); cc = obs.all(1); best = None
    for r in range(starts):
        rng = np.random.default_rng(seed0 + r)
        a, m, c = init_params(dX[cc], K, rng)
        try: f = xdnp.xd_fit(y, S, R, a, m, c, w=w, tol=tol, maxiter=maxiter)
        except np.linalg.LinAlgError: continue
        if best is None or f["loglik"] > best["loglik"]: best = f
    best["K"] = K; best["n"] = len(y); best["bic"] = xdnp.bic(best["loglik"] * len(y), K, dX.shape[1], len(y)); best["obs"] = obs
    return best

def select_xd(dX, sigma, Ks=range(1, 11), **kw):
    fits = [fit_xd(dX, sigma, K, **kw) for K in Ks]; b = min(fits, key=lambda f: f["bic"]); b["all_bic"] = {f["K"]: f["bic"] for f in fits}; return b

def fit_gmm(X, Ks=range(1, 11), starts=5, seed0=20261125):
    best = None
    for K in Ks:
        g = GaussianMixture(K, covariance_type="full", n_init=starts, random_state=seed0, reg_covar=1e-6, max_iter=1000).fit(X); b = g.bic(X)
        if best is None or b < best[0]: best = (b, g, K)
    return best[1], best[2]

def total_cov(f):
    a, m, V = f["amp"], f["mean"], f["cov"]; mb = (a[:, None] * m).sum(0); d = m - mb
    return (a[:, None, None] * (V + d[:, :, None] * d[:, None, :])).sum(0)

def groups_for(data, mask):
    """Planted groups among scored programs: co-moving clusters; each sign side of the trade-off cluster; >=15 members."""
    L = data["L"]; g = {}
    for cl in L.cluster.dropna().unique():
        sel = (L.cluster == cl).values & mask
        if "tradeoff" in cl or "_vs_" in cl:
            for sgn, nm in [(1, "+"), (-1, "-")]:
                s2 = sel & (np.sign(L.loading.values) == sgn)
                if s2.sum() >= 15: g[f"{cl}{nm}"] = s2
        elif sel.sum() >= 15: g[cl] = sel
    return g

def best_f1(group, labels, scored):
    """group: bool mask over programs; labels: int component per program, -1 = unassigned; scored: bool mask."""
    out = 0.0
    G = group & scored
    for c in np.unique(labels[scored & (labels >= 0)]):
        P = (labels == c) & scored; tp = (G & P).sum()
        if tp: out = max(out, 2 * tp / (G.sum() + P.sum()))
    return float(out)

def map_labels(f, dX, sigma):
    y, S, R, obs = build_xd(dX, sigma); q, b, B, l = xdnp.estep(y, S, R, f["amp"], f["mean"], f["cov"]); return q.argmax(1), q, b
