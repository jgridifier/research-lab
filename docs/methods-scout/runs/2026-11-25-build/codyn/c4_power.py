"""codyn #52 build step 4 input (PREREG 2026-11-25 C4): size/power of raw-volume VR with the Hallett wrap null vs T,
and rejection under trends. SYNTHETIC. S=10, B=199, R=500 per cell."""
import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from codynport import variance_ratio, variance_ratio_null
S, B, R = 10, 199, 500; TS = [10, 15, 20, 30, 40, 62]; PHI = 0.3

def ar1(rng, T, k):
    e = rng.normal(0, np.sqrt(1 - PHI**2), (T + 50, k)); x = np.zeros_like(e)
    for t in range(1, T + 50): x[t] = PHI * x[t - 1] + e[t]
    return x[50:]

def panel(rng, T, scen, a=0.0):
    X = 10 + ar1(rng, T, S)
    if scen == 'S1':
        w = ar1(rng, T, S // 2); c = np.tile([1.0, -1.0], S // 2)
        X += a * c[None] * np.repeat(w, 2, axis=1)
    elif scen == 'S2':
        X += np.outer(np.arange(T) / T, rng.normal(0, 1.5, S))
    elif scen == 'S3':
        X += np.outer(1.5 * np.arange(T) / T, np.ones(S))
    return X

def trend_r2(X):
    t = np.arange(len(X)); t = t - t.mean(); Xc = X - X.mean(0)
    b = (t @ Xc) / (t @ t); return float(np.median(1 - ((Xc - np.outer(t, b))**2).sum(0) / (Xc**2).sum(0)))

cells = [('S0', 0.0), ('S1', 0.5), ('S1', 1.0), ('S2', 0.0), ('S3', 0.0)]
seeds = np.random.SeedSequence(20261125).spawn(len(cells))
out = {'prereg': 'runs/2026-11-25-build/PREREG.md C4', 'S': S, 'B': B, 'R': R, 'cells': {}}
for (scen, a), ss in zip(cells, seeds):
    key = f'{scen}' + (f'_a{a}' if scen == 'S1' else ''); out['cells'][key] = {}
    for T, st in zip(TS, ss.spawn(len(TS))):
        rng = np.random.default_rng(st); lo = hi = 0; r2 = []
        for r in range(R):
            X = panel(rng, T, scen, a); vr = variance_ratio(X)
            nl = variance_ratio_null(X, nboot=B, seed=int(rng.integers(2**31)))
            lo += vr < nl['lowerCI']; hi += vr > nl['upperCI']; r2.append(trend_r2(X))
        out['cells'][key][T] = dict(reject_compensation=lo / R, reject_synchrony=hi / R, either=(lo + hi) / R, median_trend_r2=float(np.median(r2)))
        print(key, T, out['cells'][key][T], flush=True)
# summaries
s0 = out['cells']['S0']; out['size_in_band'] = {T: 0.02 <= s0[T]['either'] <= 0.08 for T in TS}
for a in ['0.5', '1.0']:
    c = out['cells'][f'S1_a{a}']; ok = [T for T in TS if c[T]['reject_compensation'] >= 0.80]
    out[f'min_T_power80_a{a}'] = min(ok) if ok else None
out['trend_warning_triggered'] = any(out['cells'][k][T]['either'] > 0.10 for k in ['S2', 'S3'] for T in TS if T >= 20)
json.dump(out, open(os.path.join(HERE, 'c4_results.json'), 'w'), indent=1); print(json.dumps({k: v for k, v in out.items() if k != 'cells'}, indent=1))
