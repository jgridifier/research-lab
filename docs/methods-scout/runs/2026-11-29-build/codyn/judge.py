"""codynfast judging layer (build step 4, prototype; ticket #96). diagnostics() and null_test() for the raw-volume variance ratio.
Thresholds come from runs/2026-11-25-build/codyn/c4_results.json (pre-registered power study, SYNTHETIC, 10 entities, B = 199, 500 panels per cell).
The common-trend rule (warn when the linear trend of the community total explains >= 50% of its variance) is POST HOC: the pre-written rule
(median entity R2 >= 50%) never fires in the scenarios that break the null; this rule is validated on fresh seeds in judge_validate.py."""
import numpy as np
import codynport as C

MIN_T_OK, MIN_T_WARN = 62, 20       # c4: power(a=1) 0.51 at T=20, 0.77 at T=40, 0.92 at T=62; a=0.5 never reaches 0.80
TREND_R2 = 0.50
TIE_FRAC = 0.05
NAN_FRAC = 0.05

def _level(worst): return {0: "pass", 1: "warn", 2: "fail"}[worst]

def trend_r2(v):
    v = np.asarray(v, float); t = np.arange(len(v)) - (len(v) - 1) / 2
    y = v - v.mean(); den = (y ** 2).sum()
    if den == 0: return 0.0
    b = (t * y).sum() / (t * t).sum(); return float(1 - ((y - b * t) ** 2).sum() / den)

def diagnostics(X, on_shares=False):
    """Return a list of {check, level, message}. level in pass/warn/fail."""
    X = np.asarray(X, float); T, S = X.shape; out = []
    def add(check, level, msg): out.append(dict(check=check, level=level, message=msg))
    # 1 shares: the official VR is identically 0 on a closed composition
    rs = np.nansum(X, axis=1)
    closed = bool(on_shares or (T > 1 and np.allclose(rs, rs[0], rtol=1e-8, atol=0) and np.isfinite(rs).all()))
    add("shares", "fail" if closed else "pass",
        "rows sum to a constant: the variance ratio of a closed composition is 0 by construction (verified 4.07e-17); use raw volumes" if closed else "rows are free volumes")
    # 2 minimum T
    if T >= MIN_T_OK: add("min_T", "pass", f"T = {T} >= {MIN_T_OK}: power 0.92 at signal = noise (a = 1.0)")
    elif T >= MIN_T_WARN: add("min_T", "warn", f"T = {T} < {MIN_T_OK}: power to flag compensation at signal = noise is 0.51 at T=20 and 0.77 at T=40; at half that signal it stays below 0.24 up to T=62")
    else: add("min_T", "fail", f"T = {T} < {MIN_T_WARN}: power at signal = noise is at most 0.36 (T=15); a null result carries no weight")
    # 3 common trend under a wrapping null
    r2 = trend_r2(np.nan_to_num(X, nan=0.0).sum(axis=1))
    add("common_trend", "warn" if r2 >= TREND_R2 else "pass",
        f"linear trend explains {r2:.0%} of the total: a wrapping (cyclic-shift) null reads a shared trend as synchrony (89-100% false 'synchrony' at T>=20 in the pre-registered study)" if r2 >= TREND_R2 else f"linear trend explains {r2:.0%} of the total")
    # 4 ties in ranks
    # simple, exact tie count per time step
    tied = 0; tot = 0
    for t in range(T):
        v = X[t][~np.isnan(X[t])]; n = len(v)
        if n < 2: continue
        _, cnt = np.unique(v, return_counts=True); tied += int((cnt * (cnt - 1) // 2).sum()); tot += n * (n - 1) // 2
    fr = tied / tot if tot else 0.0
    add("rank_ties", "warn" if fr > TIE_FRAC else "pass", f"{fr:.1%} of within-period species pairs are tied in abundance" + (": rank shift and rank clocks average tied ranks" if fr > TIE_FRAC else ""))
    # 5 missing values filled with 0
    nf = float(np.isnan(X).mean())
    add("missing", "warn" if nf > NAN_FRAC else "pass", f"{nf:.1%} of species-period cells are absent and are filled with 0 for VR" + (" (VR is sensitive to this)" if nf > NAN_FRAC else ""))
    return out

def null_test(X, nboot=999, seed=0, level=0.95, on_shares=False):
    """VR with the Hallett cyclic-shift null, plus the diagnostics; verdict in {fail, warn, pass} and a plain reading."""
    d = diagnostics(X, on_shares=on_shares); worst = max({"pass": 0, "warn": 1, "fail": 2}[x["level"]] for x in d)
    X = np.asarray(X, float); vr = C.variance_ratio(X); nl = C.variance_ratio_null(X, nboot, seed, level)
    if worst == 2: reading = "not interpretable: a diagnostic failed"
    else:
        reading = "compensatory (VR below the null)" if vr < nl["lowerCI"] else ("synchronous (VR above the null)" if vr > nl["upperCI"] else "no evidence of compensation or synchrony")
        if worst == 1: reading += "; read with the warnings"
    return dict(vr=vr, lowerCI=nl["lowerCI"], upperCI=nl["upperCI"], verdict=_level(worst), reading=reading, diagnostics=d)
