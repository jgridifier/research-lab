"""C4 (runs/2026-11-25-build/PREREG.md): minimum T for raw-volume VR test; trend warning. SYNTHETIC."""
import json, time, numpy as np
import codynport as C
S, B, R = 10, 199, 500
Ts = [10, 15, 20, 30, 40, 62]
def ar1(rng, n, phi, size):
    e = rng.normal(0, 1, (size, n)) ; x = np.zeros((size, n)); x[:, 0] = e[:, 0] / np.sqrt(1 - phi**2)
    for t in range(1, n): x[:, t] = phi * x[:, t-1] + e[:, t]
    return x.T  # n x size
def panel(rng, T, scen, a=0.0):
    e = ar1(rng, T, .3, S); X = 10 + e
    w = ar1(rng, T, .3, 5)
    for k in range(5):
        X[:, 2*k] += a * w[:, k]; X[:, 2*k+1] -= a * w[:, k]
    tt = np.arange(T) / T
    if scen == "S2": X = X + np.outer(tt, rng.normal(0, 1.5, S))
    if scen == "S3": X = X + 1.5 * tt[:, None]
    return X
def trendR2(X):
    T = X.shape[0]; t = np.arange(T) - (T-1)/2
    r2 = []
    for j in range(X.shape[1]):
        y = X[:, j] - X[:, j].mean(); b = (t*y).sum()/(t*t).sum()
        r2.append(1 - ((y-b*t)**2).sum()/(y**2).sum())
    return float(np.median(r2))
scen = [("S0", 0.0), ("S1_a0.5", .5), ("S1_a1.0", 1.0), ("S2", 0.0), ("S3", 0.0)]
ss = np.random.SeedSequence(20261125).spawn(len(scen)*len(Ts))
out = {}; i = 0
for name, a in scen:
    out[name] = {}
    for T in Ts:
        rng = np.random.default_rng(ss[i]); i += 1
        lo = hi = 0; r2 = []; vr = []
        for r in range(R):
            X = panel(rng, T, name[:2], a)
            v = C.variance_ratio(X); nl = C.variance_ratio_null(X, B, seed=int(rng.integers(1<<30)))
            lo += v < nl["lowerCI"]; hi += v > nl["upperCI"]; r2.append(trendR2(X)); vr.append(v)
        out[name][T] = dict(lower=lo/R, upper=hi/R, either=(lo+hi)/R, median_trend_R2=float(np.median(r2)), mean_VR=float(np.mean(vr)))
        print(name, T, out[name][T], flush=True)
mc = float(np.sqrt(.05*.95/R))
res = dict(mc_se=mc, grid=out)
res["size_in_band_T>=20"] = {T: bool(.02 <= out["S0"][T]["either"] <= .08) for T in Ts if T >= 20}
res["min_T_power_ge_0.80"] = {n: next((T for T in Ts if out[n][T]["lower"] >= .8), None) for n in ["S1_a0.5", "S1_a1.0"]}
res["trend_either_gt_0.10_at_T>=20"] = {n: {T: out[n][T]["either"] for T in Ts if T >= 20 and out[n][T]["either"] > .10} for n in ["S2", "S3"]}
json.dump(res, open("c4_results.json", "w"), indent=1)
print({k: v for k, v in res.items() if k != "grid"})
