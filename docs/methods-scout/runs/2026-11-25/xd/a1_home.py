"""A1 (PREREG 2026-11-25): (i) parity of xd_core vs Bovy's C extreme-deconvolution (BSD-3, built on the box against GSL);
(ii) the paper's central claim on SYNTHETIC replicates: XD recovers the underlying mixture; a GMM on noisy points is broadened."""
import sys, json, time, numpy as np
sys.path.insert(0, '/workspace/scout-xd-1125/xdsrc/py'); from extreme_deconvolution import extreme_deconvolution as xdC
import xd_core as X
from sklearn.mixture import GaussianMixture
from scipy.stats import multivariate_normal as mvn
out = {'prereg': 'runs/2026-11-25-build/PREREG.md A1', 'oracle': 'jobovy/extreme-deconvolution (git HEAD cloned 2026-11-25), C via ctypes, GSL 2.x from micromamba'}
rng = np.random.default_rng(20261125)
TRUE_A = np.array([0.5, 0.3, 0.2]); TRUE_M = np.array([[0., 0.], [3., 1.], [-2., 3.]])
TRUE_V = np.array([[[1.0, 0.6], [0.6, 0.8]], [[0.3, -0.1], [-0.1, 0.5]], [[0.6, 0.0], [0.0, 0.2]]])
def draw(n, rng):
    z = rng.choice(3, n, p=TRUE_A); v = np.array([rng.multivariate_normal(TRUE_M[k], TRUE_V[k]) for k in z])
    sd = rng.uniform(0.2, 1.0, (n, 2)); rho = rng.uniform(-0.5, 0.5, n)
    S = np.stack([[[a * a, r * a * b], [r * a * b, b * b]] for (a, b), r in zip(sd, rho)])
    x = v + np.array([rng.multivariate_normal([0, 0], s) for s in S]); return x, S, v, z
# (i) parity -- (a) full 2-D; (b) every point a random 1-D projection of 2-D (R_i 1x2), as in the paper's Hipparcos use
x, S, v, z = draw(2000, rng)
a0 = np.array([1/3] * 3); m0 = np.array([[-1., 0.], [1., 0.], [0., 2.]]); V0 = np.tile(np.eye(2), (3, 1, 1))
NIT = 500
par = {}
for case in ['full_2d', 'projected_1d']:
    if case == 'full_2d':
        d = X.Data.from_masked(x, S, np.ones_like(x, bool)); yC, SC, RC = x, S, None
    else:
        ang = rng.uniform(0, np.pi, len(x)); R = np.stack([[[np.cos(t), np.sin(t)]] for t in ang])
        yC = np.einsum('nab,nb->na', R, v) + rng.normal(0, 0.5, (len(x), 1)); SC = np.full((len(x), 1, 1), 0.25)
        d = X.Data(list(yC), list(SC), list(R), 2); RC = R
    aC, mC, VC = a0.copy(), m0.copy(), V0.copy()
    t0 = time.perf_counter()
    # C stops when the avg log-lik gain <= tol (it never starts with tol < 0), so tol = 1e-300 runs to maxiter unless the gain is exactly 0
    import os, glob; lf = f'/tmp/xdC_{case}'; [os.remove(p) for p in glob.glob(lf + '*')]
    kw = dict(projection=RC) if RC is not None else {}
    llC = xdC(yC, SC, aC, mC, VC, tol=1e-300, maxiter=NIT, logfile=lf, **kw)
    tC = time.perf_counter() - t0
    nC = sum(1 for l in open(lf + '_loglike.log') if l.strip() and not l.startswith('#')) if os.path.exists(lf + '_loglike.log') else None
    t0 = time.perf_counter(); f = X.em(d, a0, m0, V0, maxiter=nC or NIT, fixed_iters=True); tP = time.perf_counter() - t0
    llP_at_C, _ = X.loglik(d, aC, mC, VC)
    par[case] = dict(C_avgll_returned=float(llC), ours_avgll_final=f['avgll'], ours_avgll_at_C_params=llP_at_C / d.n,
                     max_abs_da=float(np.max(np.abs(f['a'] - aC))), max_abs_dm=float(np.max(np.abs(f['m'] - mC))), max_abs_dV=float(np.max(np.abs(f['V'] - VC))),
                     iters_C_logged=nC, iters_ours=f['iters'], seconds_C=tC, seconds_ours=tP, ours_hist_last=f['hist'][-1])
    par[case]['pass'] = bool(abs(par[case]['ours_avgll_final'] - par[case]['ours_avgll_at_C_params']) <= 1e-8 and max(par[case]['max_abs_da'], par[case]['max_abs_dm'], par[case]['max_abs_dV']) <= 1e-6)
out['parity'] = par
# (ii) 20 replicates: KL(truth || fit) by Monte Carlo
def logpdf_mix(Y, a, m, V): return np.log(sum(a[k] * mvn(m[k], V[k]).pdf(Y) for k in range(len(a))))
reps = []
for r in range(20):
    rr = np.random.default_rng(20261125 + 100 + r); x, S, v, z = draw(1500, rr)
    d = X.Data.from_masked(x, S, np.ones_like(x, bool)); Sbar = S.mean(0)
    fx = X.fit_best(d, x, 3, Sbar, seeds=[20261125 + k for k in range(5)])
    g = GaussianMixture(3, covariance_type='full', n_init=5, random_state=20261125).fit(x)
    Ymc, *_ = draw(1, rr)  # placeholder to keep rng order simple
    zt = rr.choice(3, 100000, p=TRUE_A); Yt = TRUE_M[zt] + np.einsum('nab,nb->na', np.linalg.cholesky(TRUE_V)[zt], rr.standard_normal((100000, 2)))
    lt = logpdf_mix(Yt, TRUE_A, TRUE_M, TRUE_V)
    klx = float(np.mean(lt - logpdf_mix(Yt, fx['a'], fx['m'], fx['V']))); klg = float(np.mean(lt - logpdf_mix(Yt, g.weights_, g.means_, g.covariances_)))
    reps.append(dict(rep=r, kl_xd=klx, kl_gmm=klg, xd_better=klx < klg, tr_V_xd=float(np.trace(fx['V'], axis1=1, axis2=2).sum()), tr_V_gmm=float(np.trace(g.covariances_, axis1=1, axis2=2).sum())))
out['claim'] = dict(reps=reps, n_xd_better=sum(r['xd_better'] for r in reps), median_kl_xd=float(np.median([r['kl_xd'] for r in reps])), median_kl_gmm=float(np.median([r['kl_gmm'] for r in reps])),
                    true_trV=float(np.trace(TRUE_V, axis1=1, axis2=2).sum()))
out['claim']['pass'] = out['claim']['n_xd_better'] >= 18
json.dump(out, open('a1_home.json', 'w'), indent=1)
print(json.dumps(out['parity'], indent=1)); print({k: v for k, v in out['claim'].items() if k != 'reps'})
