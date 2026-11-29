"""Post-hoc validation of the common-trend rule (R2 of the community total >= 0.5) on FRESH seeds (SeedSequence(20261129)); same panels as c4_power.
Not pre-registered: reported as such. SYNTHETIC."""
import json, numpy as np
import judge as J
S, R = 10, 500; Ts = [20, 30, 40, 62]
def ar1(rng, n, phi, size):
    e = rng.normal(0, 1, (size, n)); x = np.zeros((size, n)); x[:, 0] = e[:, 0] / np.sqrt(1 - phi**2)
    for t in range(1, n): x[:, t] = phi * x[:, t-1] + e[:, t]
    return x.T
def panel(rng, T, scen, a=0.0):
    X = 10 + ar1(rng, T, .3, S); w = ar1(rng, T, .3, 5)
    for k in range(5): X[:, 2*k] += a * w[:, k]; X[:, 2*k+1] -= a * w[:, k]
    tt = np.arange(T) / T
    if scen == "S2": X = X + np.outer(tt, rng.normal(0, 1.5, S))
    if scen == "S3": X = X + 1.5 * tt[:, None]
    return X
scen = [("S0", 0.0), ("S1_a1.0", 1.0), ("S2", 0.0), ("S3", 0.0)]
ss = np.random.SeedSequence(20261129).spawn(len(scen) * len(Ts)); i = 0; out = {}
for name, a in scen:
    out[name] = {}
    for T in Ts:
        rng = np.random.default_rng(ss[i]); i += 1; flag = 0
        for r in range(R):
            d = J.diagnostics(panel(rng, T, name[:2], a)); flag += next(x["level"] for x in d if x["check"] == "common_trend") == "warn"
        out[name][T] = flag / R
res = dict(rule="warn if R2(linear trend of the community total) >= 0.5", R=R, flag_rate=out)
json.dump(res, open("judge_validate.json", "w"), indent=1); print(json.dumps(res))
