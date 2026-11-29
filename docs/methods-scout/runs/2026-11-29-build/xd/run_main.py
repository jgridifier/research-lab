"""A2, A3, A5, A4(ii) for one (seed, book). usage: run_main.py <seed> <book>. SYNTHETIC mock ZBB only. PREREG: runs/2026-11-25-build/PREREG.md."""
import sys, json, time, pickle, numpy as np
from sklearn.metrics import adjusted_rand_score
import xd_lib as X, xdnp, ebnmport
seed, book = sys.argv[1], sys.argv[2]; t0 = time.time()
d = X.load(seed, book); dX = X.changes(d["Y"]); dT = X.changes(d["Ytrue"]); sg = d["sigma"]; n, D = dX.shape
obs = ~np.isnan(dX); cc = obs.all(1); keep = obs.sum(1) >= 2
res = dict(seed=seed, book=book, D=D, n_programs=n, n_complete=int(cc.sum()), n_keep=int(keep.sum()), change_years=d["years"][1:])
log = lambda *a: print(f"[{seed} {book} {time.time()-t0:.0f}s]", *a, flush=True)
# ---- A2 primary: complete cases
xcc = X.select_xd(dX[cc], sg[cc]); log("XD-CC K", xcc["K"], xcc["all_bic"])
g, Kg = X.fit_gmm(dX[cc]); log("GMM K", Kg)
from sklearn.cluster import KMeans
km = KMeans(xcc["K"], n_init=5, random_state=20261125).fit(dX[cc])
lab_x = np.full(n, -1); lab_g = np.full(n, -1); lab_k = np.full(n, -1)
lab_x[cc] = X.map_labels(xcc, dX[cc], sg[cc])[0]; lab_g[cc] = g.predict(dX[cc]); lab_k[cc] = km.labels_
groups = X.groups_for(d, cc); prim = {}
for nm, m in groups.items():
    prim[nm] = dict(n=int((m & cc).sum()), xd=X.best_f1(m, lab_x, cc), gmm=X.best_f1(m, lab_g, cc), kmeans=X.best_f1(m, lab_k, cc))
res["A2_primary"] = dict(K_xd=xcc["K"], K_gmm=Kg, groups=prim, xd_bic=xcc["all_bic"],
    n_groups=len(prim), n_xd_beats_gmm_by_005=int(sum(v["xd"] - v["gmm"] >= .05 for v in prim.values())))
# ---- A2 secondary: all programs with >=2 observed changes
xall = X.select_xd(dX[keep], sg[keep]); log("XD-all K", xall["K"])
lab_xa = np.full(n, -1); lab_xa[keep] = X.map_labels(xall, dX[keep], sg[keep])[0]
groups2 = X.groups_for(d, keep); sec = {}
for nm, m in groups2.items():
    sec[nm] = dict(n=int((m & keep).sum()), xd_all=X.best_f1(m, lab_xa, keep), gmm_cc_only=X.best_f1(m, lab_g, keep))
res["A2_secondary"] = dict(K_xd=xall["K"], groups=sec, xd_bic=xall["all_bic"])
# ---- A3(a) noise share on complete cases
trx = float(np.trace(np.cov(dX[cc].T))); trt = float(np.trace(np.cov(dT[cc].T))); trs = float(np.trace(X.total_cov(xcc)))
res["A3a"] = dict(tr_cov_x=trx, tr_cov_true=trt, tr_xd_underlying=trs, noise_share_key=1 - trt / trx, noise_share_xd=1 - trs / trx, noise_share_naive=0.0,
    abs_err_points=abs((1 - trs / trx) - (1 - trt / trx)) * 100)
# ---- A3(b) denoise last-year change
last = obs[:, -1] & keep & ~np.isnan(dT[:, -1]); idx = np.flatnonzero(keep)
q, b = X.map_labels(xall, dX[keep], sg[keep])[1:]; pm_all = np.full(n, np.nan); pm_all[keep] = (q * b[:, :, -1]).sum(1)
x_l = dX[last, -1]; s_l = np.sqrt(2) * sg[last]; e = ebnmport.ebnm_ash(x_l, s_l, mode=float(np.median(x_l)))
tl = dT[last, -1]; rm = lambda v: float(np.sqrt(np.mean((v - tl) ** 2)))
res["A3b"] = dict(n=int(last.sum()), rmse_raw=rm(x_l), rmse_ebnm_ash=rm(e["post_mean"]), rmse_xd=rm(pm_all[last]),
    xd_vs_ebnm_pct=100 * (rm(pm_all[last]) / rm(e["post_mean"]) - 1), pass_ge3pct_better=bool(rm(pm_all[last]) <= .97 * rm(e["post_mean"])))
# ---- A5 stability (windows) -- Corning-like only
if book == "Corning":
    ccw = cc; early, late = slice(0, 3), slice(2, 5); out = {}
    fe = X.select_xd(dX[ccw][:, early], sg[ccw], Ks=range(1, 9), starts=3); fl = X.select_xd(dX[ccw][:, late], sg[ccw], Ks=range(1, 9), starts=3)
    le = X.map_labels(fe, dX[ccw][:, early], sg[ccw])[0]; ll = X.map_labels(fl, dX[ccw][:, late], sg[ccw])[0]
    ge, Ke = X.fit_gmm(dX[ccw][:, early], Ks=range(1, 9), starts=3); gl, Kl = X.fit_gmm(dX[ccw][:, late], Ks=range(1, 9), starts=3)
    res["A5"] = dict(n_common=int(ccw.sum()), xd=dict(K_early=fe["K"], K_late=fl["K"], ARI=float(adjusted_rand_score(le, ll))),
                     gmm=dict(K_early=Ke, K_late=Kl, ARI=float(adjusted_rand_score(ge.predict(dX[ccw][:, early]), gl.predict(dX[ccw][:, late])))))
    log("A5", res["A5"])
# ---- A4(ii) noise only
rng = np.random.default_rng(20261129); y, S, R, ob = X.build_xd(dX[keep], sg[keep]); Z = np.zeros_like(y)
for i in range(len(y)):
    o = np.flatnonzero(ob[i]); Z[i, o] = rng.multivariate_normal(np.zeros(len(o)), S[i][np.ix_(o, o)])
Zx = np.where(ob, Z, np.nan); fn = X.select_xd(Zx, sg[keep], Ks=range(1, 7), starts=2, tol=1e-6, maxiter=500)
mean_trS = float(np.mean([np.trace(S[i][np.ix_(np.flatnonzero(ob[i]), np.flatnonzero(ob[i]))]) / ob[i].sum() * D for i in range(len(y))]))
zc = ob.all(1); gz, Kz = X.fit_gmm(Zx[zc], Ks=range(1, 7), starts=2)
res["A4_noise_only"] = dict(K_xd=fn["K"], tr_underlying=float(np.trace(X.total_cov(fn))), mean_tr_S_scaled_to_D=mean_trS, ratio=float(np.trace(X.total_cov(fn)) / mean_trS),
    pass_ratio_lt_10pct=bool(np.trace(X.total_cov(fn)) / mean_trS < .10), pass_K1=bool(fn["K"] == 1), K_gmm_on_noise=Kz)
res["seconds"] = time.time() - t0
json.dump(res, open(f"main_{seed}_{book}.json", "w"), indent=1, default=float)
pickle.dump(dict(xcc=xcc, xall=xall, gmm_K=Kg, lab_x=lab_x, lab_g=lab_g, lab_xa=lab_xa, cc=cc, keep=keep, pm_all=pm_all), open(f"fits_{seed}_{book}.pkl", "wb"))
log("done")
