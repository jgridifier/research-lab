"""judgefusion: a judge-agnostic statistics layer for clause-level compliance judgments.
Any judge (LLM wrapper, NLI model, rule, human) contributes rows (item, judge, label[, probs]).
Classes are integers 0..K-1. Pure numpy; research code for C2, not a package."""
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.stats import norm
from sklearn.isotonic import IsotonicRegression

def to_matrix(judgments, items, judges):
    """judgments: iterable of (item, judge, label). Returns L[n_items, n_judges] with -1 = missing."""
    ii = {x: k for k, x in enumerate(items)}; jj = {x: k for k, x in enumerate(judges)}
    L = -np.ones((len(items), len(judges)), int)
    for it, j, lab in judgments: L[ii[it], jj[j]] = lab
    return L

def confusions(L, y, K, alpha=1.0):
    """Per-judge confusion theta[j, true, said] with Dirichlet(alpha) smoothing (posterior mean)."""
    th = np.full((L.shape[1], K, K), alpha)
    for j in range(L.shape[1]):
        m = L[:, j] >= 0; np.add.at(th[j], (y[m], L[m, j]), 1)
    return th / th.sum(-1, keepdims=True)

def posterior(L, theta, prior):
    """prior: [n_items, K] or [K]. Returns p(y | judges) assuming conditionally independent judges."""
    lp = np.log(np.broadcast_to(prior, (L.shape[0], theta.shape[1])))
    lp = lp.copy()
    for j in range(L.shape[1]):
        m = L[:, j] >= 0; lp[m] += np.log(theta[j][:, L[m, j]]).T
    lp -= lp.max(1, keepdims=True); p = np.exp(lp); return p / p.sum(1, keepdims=True)

def fuse(L, K, gold=None, prior=None, iters=50, alpha=1.0):
    """Bayesian Dawid-Skene if gold (labels for the first len(gold) rows) is given; else unsupervised DS EM.
    Returns (posterior over all rows, per-judge confusion)."""
    prior = np.ones(K) / K if prior is None else prior
    if gold is not None:
        th = confusions(L[:len(gold)], gold, K, alpha); return posterior(L, th, prior), th
    # unsupervised EM from majority-vote init
    T = np.zeros((L.shape[0], K))
    for j in range(L.shape[1]):
        m = L[:, j] >= 0; T[np.where(m)[0], L[m, j]] += 1
    T = (T + 1e-3) / (T + 1e-3).sum(1, keepdims=True)
    for _ in range(iters):
        th = np.full((L.shape[1], K, K), alpha)
        for j in range(L.shape[1]):
            m = L[:, j] >= 0
            for c in range(K): th[j, :, c] += T[m][L[m, j] == c].sum(0)
        th /= th.sum(-1, keepdims=True)
        pi = T.mean(0) if np.ndim(prior) == 1 else prior
        T = posterior(L, th, pi)
    return T, th

def ece(P, y, bins=15):
    c = P.max(1); a = (P.argmax(1) == y).astype(float); e = 0.0
    edges = np.linspace(0, 1, bins + 1)
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (c > lo) & (c <= hi)
        if m.any(): e += m.mean() * abs(a[m].mean() - c[m].mean())
    return e

def temperature(P_cal, y_cal):
    lg = np.log(np.clip(P_cal, 1e-6, 1))
    f = lambda T: -np.mean(np.log(np.clip(_soft(lg / T)[np.arange(len(y_cal)), y_cal], 1e-12, 1)))
    T = minimize_scalar(f, bounds=(0.05, 20), method='bounded').x
    return lambda P: _soft(np.log(np.clip(P, 1e-6, 1)) / T), T
def _soft(z): z = z - z.max(1, keepdims=True); e = np.exp(z); return e / e.sum(1, keepdims=True)

def isotonic_toplabel(P_cal, y_cal):
    ir = IsotonicRegression(y_min=0, y_max=1, out_of_bounds='clip').fit(P_cal.max(1), (P_cal.argmax(1) == y_cal).astype(float))
    def apply(P):
        top = P.argmax(1); c = np.clip(ir.predict(P.max(1)), 1e-4, 1 - 1e-4)
        rest = P.copy(); rest[np.arange(len(P)), top] = 0; s = rest.sum(1, keepdims=True)
        rest = np.where(s > 0, rest / np.where(s > 0, s, 1), (1 - np.eye(P.shape[1])[top]) / (P.shape[1] - 1))
        out = rest * (1 - c)[:, None]; out[np.arange(len(P)), top] = c; return out
    return apply

def conformal_sets(P_cal, y_cal, P, alpha=0.1):
    s = 1 - P_cal[np.arange(len(y_cal)), y_cal]; n = len(s)
    q = np.quantile(s, min(1, np.ceil((n + 1) * (1 - alpha)) / n), method='higher')
    return (1 - P) <= q

def abstain_threshold(P_cal, y_cal, target=0.05):
    c = P_cal.max(1); ok = P_cal.argmax(1) == y_cal
    for k in np.unique(c):
        m = c >= k
        if (1 - ok[m].mean()) <= target: return k
    return 1.01

def coverage_interval(f_all, y_audit, f_audit, alpha=0.1, tuned=False):
    """Prediction-powered CI for the mean of y (e.g. share supported). f_all: predictions on all N items;
    (y_audit, f_audit): gold and predictions on the n audited items. tuned=True -> PPI++ lambda."""
    N, n = len(f_all), len(y_audit)
    lam = 1.0
    if tuned:
        c = np.cov(y_audit, f_audit)[0, 1]; lam = np.clip(c / ((1 + n / N) * np.var(f_audit, ddof=1) + 1e-12), 0, 1)
    est = lam * f_all.mean() + np.mean(y_audit - lam * f_audit)
    se = np.sqrt(lam**2 * np.var(f_all, ddof=1) / N + np.var(y_audit - lam * f_audit, ddof=1) / n)
    z = norm.ppf(1 - alpha / 2); return est - z * se, est + z * se

def classical_interval(y_audit, alpha=0.1):
    n = len(y_audit); m = y_audit.mean(); se = np.sqrt(max(m * (1 - m), 1e-12) / n); z = norm.ppf(1 - alpha / 2)
    return m - z * se, m + z * se
