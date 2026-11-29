"""A1(i): parity vs Bovy's C on a 2-D, 3-component SYNTHETIC set (n=2000, heteroscedastic noise, 20% missing one dim), fixed 500 iterations."""
import sys, json, time, numpy as np
sys.path.insert(0, '/workspace/scout-xd-1125/xdsrc/py')
from extreme_deconvolution import extreme_deconvolution as C_xd
import xdnp
rng = np.random.default_rng(20261129)
n, K = 2000, 3
amp_t = np.array([.5, .3, .2]); mu_t = np.array([[0., 0.], [3., 2.], [-2., 3.]])
V_t = np.array([[[1, .5], [.5, 1]], [[.6, -.3], [-.3, .5]], [[.8, 0], [0, .3]]], float)
z = rng.choice(K, n, p=amp_t); x = np.array([rng.multivariate_normal(mu_t[k], V_t[k]) for k in z])
sd = rng.uniform(.2, 1.0, (n, 2)) * 1.0
S = np.zeros((n, 2, 2)); S[:, 0, 0] = sd[:, 0] ** 2; S[:, 1, 1] = sd[:, 1] ** 2; S[:, 0, 1] = S[:, 1, 0] = .3 * sd[:, 0] * sd[:, 1]
y = x + np.array([rng.multivariate_normal([0, 0], S[i]) for i in range(n)])
R = np.tile(np.eye(2), (n, 1, 1)); miss = rng.random(n) < .2; which = rng.integers(0, 2, n)
for i in np.flatnonzero(miss):
    R[i, which[i], :] = 0; y[i, which[i]] = 0; S[i, which[i], :] = 0; S[i, :, which[i]] = 0; S[i, which[i], which[i]] = 1
amp0 = np.ones(K) / K; mean0 = mu_t + rng.normal(0, 1, (K, 2)); cov0 = np.tile(np.eye(2) * 2, (K, 1, 1))

res = {}
xdnp.xd_fit(y[:50], S[:50], R[:50], amp0, mean0, cov0, w=0.0, backend="numba", fixed_iters=2)
for backend in ["numpy", "numba"]:
    t0 = time.time(); f = xdnp.xd_fit(y, S, R, amp0, mean0, cov0, w=0.0, backend=backend, fixed_iters=500); res[backend + "_s"] = time.time() - t0
    res[backend] = f
a, m, c = amp0.copy(), mean0.copy(), cov0.copy()
t0 = time.time(); Lc = C_xd(y, S, a, m, c, projection=R, w=0.0, tol=1e-30, maxiter=500); tc = time.time() - t0
def aligned(f):  # components keep identity through EM from the same init
    return max(np.abs(f['amp'] - a).max(), np.abs(f['mean'] - m).max(), np.abs(f['cov'] - c).max())
out = dict(n=n, iters=500, missing_frac=float(miss.mean()), C_avg_loglik=float(Lc), C_seconds=tc)
for bk in ["numpy", "numba"]:
    f = res[bk]; out[bk] = dict(avg_loglik=f['loglik'], dloglik_vs_C=abs(f['loglik'] - float(Lc)), max_param_diff_vs_C=float(aligned(f)), seconds=res[bk + "_s"], iters_run=f['iters'])
out["numpy_vs_numba_max_param_diff"] = float(max(np.abs(res['numpy'][k] - res['numba'][k]).max() for k in ['amp', 'mean', 'cov']))
out["pass_loglik_1e-8"] = bool(out["numba"]["dloglik_vs_C"] < 1e-8 and out["numpy"]["dloglik_vs_C"] < 1e-8)
out["pass_params_1e-6"] = bool(out["numba"]["max_param_diff_vs_C"] < 1e-6 and out["numpy"]["max_param_diff_vs_C"] < 1e-6)
print(json.dumps(out, indent=1)); json.dump(out, open('a1_parity.json', 'w'), indent=1)
