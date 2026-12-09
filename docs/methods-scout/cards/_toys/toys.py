#!/usr/bin/env python3
"""Toy examples printed on the research cards' "The math" tabs. Run: python3 toys.py
Pure Python + NumPy; every number on a card's toy box comes from this script."""
import math
import numpy as np

expit = lambda u: 1 / (1 + math.exp(-u))
logit = lambda p: math.log(p / (1 - p))
Phi = lambda t: 0.5 * (1 + math.erf(t / math.sqrt(2)))

print("== ecofolio: three programs on v = a m^z, a=0.04, z=1.5")
a, z, m = 0.04, 1.5, [1, 4, 16]
cv = lambda mm: math.sqrt(a * mm ** z) / mm
avg = sum(cv(x) for x in m) / 3
M, cvp = sum(m), 0.060
print([round(cv(x), 3) for x in m], "avg", round(avg, 3), "CV(M)", round(cv(M), 3),
      "PE_avgCV", round(avg / cvp, 2), "PE_mv", round(cv(M) / cvp, 2))

print("== pim: A={1.0,2.0} vs B={1.5,3.0,4.0}")
A, B = [1.0, 2.0], [1.5, 3.0, 4.0]
I = [1 if x < y else (0.5 if x == y else 0) for x in A for y in B]
pi = sum(I) / len(I)
print("PI", round(pi, 3), "beta", round(logit(pi), 2))
for p1, iqr in [(0.606, 1.8), (0.460, 2.5)]:
    print("per-unit", p1, "IQR", iqr, "-> per-IQR", round(expit(logit(p1) * iqr), 3))

print("== ebnm: x=(2,0.5,-0.5,3), s=1, normal prior")
x, s = [2.0, 0.5, -0.5, 3.0], 1.0
mu = sum(x) / 4
v = sum((xi - mu) ** 2 for xi in x) / 4
sig2 = max(0.0, v - s * s)
Bf = sig2 / (sig2 + s * s)
pm = [mu + Bf * (xi - mu) for xi in x]
psd = math.sqrt(sig2 * s * s / (sig2 + s * s))
lfsr = [min(Phi(-p / psd), 1 - Phi(-p / psd)) for p in pm]
print("mu", mu, "spread", round(v, 3), "sigma2", round(sig2, 3), "B", round(Bf, 3),
      "post", [round(p, 2) for p in pm], "sd", round(psd, 2), "lfsr", [round(l, 3) for l in lfsr])

print("== CRQA: a=(1,2,2,3,1), b=(2,2,3,1,1); DRP(k) = share of t with a_t == b_{t+k}")
aa, bb = [1, 2, 2, 3, 1], [2, 2, 3, 1, 1]
for k in (-2, -1, 0, 1, 2):
    pairs = [(t, t + k) for t in range(5) if 0 <= t + k < 5]
    hits = sum(aa[t] == bb[u] for t, u in pairs)
    print("k", k, f"{hits}/{len(pairs)}")

print("== IDR: x=(1,2,3,4), y=(0.5,2.0,1.0,3.0), isotonic in x (CDF non-increasing in x)")
def pava_nonincreasing(v):
    out = []
    for val in v:
        out.append([val, 1])
        while len(out) > 1 and out[-2][0] < out[-1][0]:
            m2, w2 = out.pop(); m1, w1 = out.pop()
            out.append([(m1 * w1 + m2 * w2) / (w1 + w2), w1 + w2])
    r = []
    for mval, w in out:
        r += [mval] * w
    return r
y = [0.5, 2.0, 1.0, 3.0]
for thr in sorted(set(y)):
    ind = [1 if yi <= thr else 0 for yi in y]
    print("z", thr, "1{y<=z}", ind, "IDR F(z)", pava_nonincreasing(ind))

print("== CCM: Sugihara-style coupled logistic maps, X drives Y (beta_yx = 0.1), E = 2")
n = 400
X = np.zeros(n); Y = np.zeros(n); X[0], Y[0] = 0.4, 0.2
for t in range(1, n):
    X[t] = 3.8 * X[t-1] * (1 - X[t-1])
    Y[t] = Y[t-1] * (3.5 - 3.5 * Y[t-1] - 0.1 * X[t-1])
def ccm(src, tgt, L, E=2, reps=50, seed=1):
    rng = np.random.default_rng(seed)
    Mf = np.column_stack([src[E-1-i:len(src)-i] for i in range(E)]); T = tgt[E-1:]
    rs = []
    for _ in range(reps):
        lib = rng.choice(len(Mf), L, replace=False)
        pred = []
        for t in range(len(Mf)):
            d = np.linalg.norm(Mf[lib] - Mf[t], axis=1); keep = lib != t
            dd, ll = d[keep], lib[keep]; o = np.argsort(dd)[:E+1]; d1 = max(dd[o[0]], 1e-12)
            w = np.exp(-dd[o] / d1); pred.append((w * T[ll[o]]).sum() / w.sum())
        rs.append(np.corrcoef(pred, T)[0, 1])
    return float(np.mean(rs))
for L in (10, 25, 100, 300):
    print("L", L, "Y-manifold recovers X (X->Y)", round(ccm(Y, X, L), 2), "| X-manifold recovers Y", round(ccm(X, Y, L), 2))

print("== kairos/EPPM: 3 months x 3 segments")
C = [[60, 30, 10], [40, 40, 20], [20, 30, 50]]
S = [[c / sum(r) for c in r] for r in C]
mean = [sum(S[i][j] for i in range(3)) / 3 for j in range(3)]
print("shares", [[round(v, 2) for v in r] for r in S], "column means", [round(v, 3) for v in mean])
print("EPPM", [[round(max(0, S[i][j] - mean[j]), 3) for j in range(3)] for i in range(3)])
def modes(seq):
    return sum(1 for i in range(len(seq)) if (i == 0 or seq[i] > seq[i-1]) and (i == len(seq)-1 or seq[i] >= seq[i+1]) and seq[i] > 0)
print("modes per segment in this order", [modes([S[i][j] for i in range(3)]) for j in range(3)])

print("== kairos/CA + event date on the same 3x3 toy")
N = np.array([[60, 30, 10], [40, 40, 20], [20, 30, 50]], float)
P = N / N.sum(); r = P.sum(1); c = P.sum(0)
Sres = np.diag(r ** -.5) @ (P - np.outer(r, c)) @ np.diag(c ** -.5)
U, s, Vt = np.linalg.svd(Sres)
sign = 1.0  # sign of a CA axis is arbitrary
Fr = (np.diag(r ** -.5) @ U * s)[:, 0]
Gstd = (np.diag(c ** -.5) @ Vt.T)[:, 0]
print("inertia share axis1", round(s[0] ** 2 / (s ** 2).sum(), 3))
print("row coords axis1", Fr.round(3), "check via profiles", ((N / N.sum(1, keepdims=True)) @ Gstd).round(3))
t = np.array([2018, 2020, 2022.]); X = np.c_[np.ones(3), Fr]
b = np.linalg.lstsq(X, t, rcond=None)[0]
print("event model beta", b.round(3), "fitted", (X @ b).round(2))
new = np.array([50, 35, 15.]); f = (new / new.sum()) @ Gstd
print("new mix 50/35/15: coord", round(f, 3), "event date", round(b[0] + b[1] * f, 2))

print("== Lovell rho: clr series u, v over 4 periods; market m = (0,1,2,3)")
m = np.array([0, 1, 2, 3.])
u = 0.5 * m + np.array([0.1, -0.1, -0.1, 0.1]); v = -0.5 * m + np.array([0.1, -0.1, 0.1, -0.1])
sv = lambda x: np.var(x, ddof=1)
rho = lambda a, b: 1 - sv(a - b) / (sv(a) + sv(b))
print("u", u.round(2), "v", v.round(2), "var u", round(sv(u), 4), "var v", round(sv(v), 4), "var(u-v)", round(sv(u - v), 4), "raw rho", round(rho(u, v), 3))
Z = np.c_[np.ones(4), m]; ru = u - Z @ np.linalg.lstsq(Z, u, rcond=None)[0]; rv = v - Z @ np.linalg.lstsq(Z, v, rcond=None)[0]
print("level residuals u", ru.round(3), "v", rv.round(3), "level-partial rho", round(rho(ru, rv), 3))
du, dv, dm = np.diff(u), np.diff(v), np.diff(m)
Zi = np.c_[np.ones(3), dm]
print("increments du", du.round(2), "dv", dv.round(2), "dm", dm, "(dm is constant, so [1, dm] is rank 1: partial on increments = demeaned increments)")
eu, ev = du - du.mean(), dv - dv.mean()
print("demeaned increments u", eu.round(3), "v", ev.round(3), "increment-partial rho", round(rho(eu, ev), 3))

print("== ecotraj directionality: path y1=(0,0), y2=(1,0), y3=(2,1)")
y = np.array([[0, 0], [1, 0], [2, 1.]])
s12 = np.linalg.norm(y[1] - y[0]); s23 = np.linalg.norm(y[2] - y[1])
a = y[1] - y[0]; b = y[2] - y[1]; th = np.degrees(np.arccos(a @ b / (s12 * s23)))
print("s12", round(s12, 3), "s23", round(s23, 3), "theta", round(th, 1), "dir", round(1 - th / 180, 3))
print("sign-flip null with 2 steps: flips (+,+) dir", round(1 - th / 180, 3), "(+,-) or (-,+): angle", round(180 - th, 1), "dir", round(1 - (180 - th) / 180, 3), "(-,-) dir", round(1 - th / 180, 3))
print("p = share of the 4 sign vectors with dir >= observed =", 2 / 4)

print("== pim firm-clustered meat: firms A,B,C in two years; pair scores u (one covariate)")
u1 = {('A', 'B'): 0.2, ('A', 'C'): -0.1, ('B', 'C'): 0.3}; u2 = {('A', 'B'): 0.25, ('A', 'C'): -0.05, ('B', 'C'): 0.2}
def meat(groups):  # groups: list of (pair key in cluster ids, u)
    S = {}; V = {}
    for (a, b), u in groups:
        S[a] = S.get(a, 0) + u; S[b] = S.get(b, 0) + u; k = tuple(sorted((a, b))); V[k] = V.get(k, 0) + u
    return sum(s * s for s in S.values()) - sum(v * v for v in V.values())
fy = [((a + '1', b + '1'), u) for (a, b), u in u1.items()] + [((a + '2', b + '2'), u) for (a, b), u in u2.items()]
fm = [((a, b), u) for (a, b), u in list(u1.items()) + list(u2.items())]
print("firm-year meat (pim sandwich)", round(meat(fy), 4), " firm meat", round(meat(fm), 4), " ratio", round(meat(fm) / meat(fy), 3))

print("== ECA: T=10 weeks, A events {3,7}, B events {2,6,9}, delT=1, tau=0")
T, Aev, Bev, dT = 10, [3, 7], [2, 6, 9], 1
kp = sum(any(t - dT <= s <= t for s in Bev) for t in Aev)
kt = sum(any(s <= t <= s + dT for t in Aev) for s in Bev)
q_p = (1 - (dT + 1) / T) ** len(Bev); q_t = (1 - (dT + 1) / T) ** len(Aev)
pp = sum(math.comb(len(Aev), k) * (1 - q_p) ** k * q_p ** (len(Aev) - k) for k in range(kp, len(Aev) + 1))
pt = sum(math.comb(len(Bev), k) * (1 - q_t) ** k * q_t ** (len(Bev) - k) for k in range(kt, len(Bev) + 1))
print("K_p", kp, "r_p", kp / len(Aev), "K_t", kt, "r_t", round(kt / len(Bev), 3),
      "P(no B in a window) =", round(q_p, 3), "Poisson p_prec", round(pp, 3), "p_trig", round(pt, 3))

print("== ECA deep dive (2026-11-19): partial ECA and the Hawkes bridge, same toy")
Cev = [3]  # a confounder event C in week 3
keep = [t for t in Aev if not any(t - dT <= c <= t for c in Cev)]
kpc = sum(any(t - dT <= s <= t for s in Bev) for t in keep)
print("partial ECA: A events with no C in [t-dT, t]:", keep, "K", kpc, "r_p(A|B, not C)", kpc / len(keep))
mu, w, rt_obs = 0.10, dT + 1, 0.40  # background A rate per week, window length, observed trigger rate
r0 = 1 - math.exp(-mu * w)
Phi = -math.log(1 - rt_obs) - mu * w
print("Hawkes bridge: null trigger rate 1-exp(-mu*w) =", round(r0, 3), " implied kernel mass Phi =", round(Phi, 3),
      " window intensity multiple (mu*w+Phi)/(mu*w) =", round((mu * w + Phi) / (mu * w), 2),
      " check E[r_t] =", round(1 - math.exp(-mu * w - Phi), 3))

print("== STATIS: three 3x3 correlation matrices (years); R3 is the odd one")
R = [np.array([[1, .8, .2], [.8, 1, .1], [.2, .1, 1]]), np.array([[1, .7, .3], [.7, 1, .2], [.3, .2, 1]]),
     np.array([[1, .1, .6], [.1, 1, .5], [.6, .5, 1]])]
J = np.eye(3) - np.ones((3, 3)) / 3
S = [J @ r @ J for r in R]; S = [s / np.linalg.eigvalsh(s)[-1] for s in S]
rvf = lambda A, B: np.trace(A @ B) / math.sqrt(np.trace(A @ A) * np.trace(B @ B))
C = np.array([[rvf(a, b) for b in S] for a in S])
w, U = np.linalg.eigh(C); u = U[:, -1] * np.sign(U[:, -1].sum()); alpha = u / u.sum()
Sp = sum(a * s for a, s in zip(alpha, S))
print("RV matrix", C.round(3).tolist(), "weights", alpha.round(3).tolist(),
      "RV to compromise", [round(float(rvf(s, Sp)), 3) for s in S])

print("== STEM: 4 programs x 3 years (log levels), two model profiles (0,1,2) up and (0,-1,0) dip")
X = np.array([[10.0, 10.2, 10.5], [8.0, 8.3, 8.5], [9.0, 8.7, 9.1], [7.0, 7.4, 7.2]])
P = np.array([[0, 1, 2], [0, -1, 0]], float)
def assign(X):
    V = X - X[:, [0]]
    return [int(np.argmax([np.corrcoef(v, p)[0, 1] for p in P])) for v in V]
lab = assign(X); cnt = np.bincount(lab, minlength=2)
import itertools
perms = list(itertools.permutations(range(3)))
exp = sum(np.bincount(assign(X[:, list(q)]), minlength=2) for q in perms) / len(perms)
btail = lambda x, n, p: sum(math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(x, n + 1))
pv = [btail(int(cnt[i]), 4, exp[i] / 4) for i in range(2)]
print("assigned", lab, "counts", cnt.tolist(), "expected over 6 orderings", [round(float(e), 3) for e in exp],
      "binomial p", [round(float(v), 3) for v in pv])

print("== Hysteresis index (Lloyd 2016): one storm, Q and C at 5 weekly steps; C peaks one week after Q")
q = np.array([1.0, 3.0, 5.0, 2.0, 1.0]); c = np.array([2.0, 2.0, 4.0, 6.0, 2.0])
qn = (q - q.min()) / np.ptp(q); cn = (c - c.min()) / np.ptp(c)
print("Q norm", qn.round(3).tolist(), "C norm", cn.round(3).tolist())
def limb(qs, cs, lev):
    for i in range(len(qs) - 1):
        a, b = qs[i], qs[i + 1]
        if (a - lev) * (b - lev) <= 0 and a != b: return cs[i] + (cs[i + 1] - cs[i]) * (lev - a) / (b - a)
k = int(np.argmax(q)); vals = []
for lev in [0.25, 0.5, 0.75]:
    r = limb(qn[:k + 1], cn[:k + 1], lev); f = limb(qn[k:], cn[k:], lev); vals.append(r - f)
    print("Q level", lev, "C rising", round(r, 3), "C falling", round(f, 3), "HI_j", round(r - f, 3))
print("HI (mean of 3 levels)", round(float(np.mean(vals)), 3), " FI = C_norm(peak) - C_norm(start) =", round(float(cn[k] - cn[0]), 3))

print("== Poset ranking (2026-11-19): 4 firms, 2 stress indicators (higher = more stressed); A=(1,1), B=(2,3), C=(3,2), D=(4,4)")
import itertools
F = {"A": (1, 1), "B": (2, 3), "C": (3, 2), "D": (4, 4)}
names = list(F)
below = {(u, v) for u in names for v in names if u != v and all(a <= b for a, b in zip(F[u], F[v])) and F[u] != F[v]}
print("dominance pairs (less stressed, more stressed):", sorted(below), "incomparable:", [(u, v) for u, v in itertools.combinations(names, 2) if (u, v) not in below and (v, u) not in below])
ext = [p for p in itertools.permutations(names) if all(p.index(u) < p.index(v) for u, v in below)]
print("linear extensions (low to high stress):", ["".join(p) for p in ext])
er = {u: sum(p.index(u) + 1 for p in ext) / len(ext) for u in names}
print("expected stress ranks", er, " P(rank of B = 2) =", sum(p.index("B") == 1 for p in ext) / len(ext))
pay = {"A": 3.0, "B": 1.0, "C": 2.0, "D": 0.5}
conc = sum(pay[v] < pay[u] for u, v in below) / len(below)
print("payouts", pay, " dominance concordance (more stressed pays less):", conc)
print("trade-off pair B vs C: indicator 1 says C more stressed -> C pays", pay["C"], "vs B", pay["B"], "(disagrees); indicator 2 says B more stressed -> B pays less (agrees)")
ideals = [frozenset(s) for k in range(5) for s in itertools.combinations(names, k) if all((u in s) for (u, v) in below if v in s)]
print("ideals (downsets):", ["".join(sorted(s)) or "{}" for s in ideals], "count", len(ideals))

print("== Phylogenetic signal / LIPA (2026-11-19): tree ((p1,p2),(p3,p4)), sister-only weights; slopes x = (0.10, 0.08, -0.02, 0.06)")
x = np.array([0.10, 0.08, -0.02, 0.06]); W = np.array([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]], float)
z = (x - x.mean()) / x.std()
lag = W @ z
I_loc = z * lag
I_glob = (len(x) / W.sum()) * (z @ W @ z) / (z @ z)
print("mean", round(x.mean(), 4), "z", z.round(3).tolist(), "neighbour z", lag.round(3).tolist(), "local I_i = z_i * lag_i", I_loc.round(3).tolist(), "global Moran I", round(I_glob, 3))
print("program minus its sister:", (x - W @ x).round(3).tolist())

print("== Liang-Kleeman information flow (2026-11-20): X_{t+1} = A X_t + e_t, A = [[0.5, 0.3], [0, 0.5]], e ~ N(0, I); x2 drives x1, not the reverse")
A = np.array([[0.5, 0.3], [0.0, 0.5]])
S = np.eye(2)
for _ in range(500): S = A @ S @ A.T + np.eye(2)   # stationary covariance (discrete Lyapunov)
D = A - np.eye(2)                                     # Euler drift, dt = 1
T21 = D[0, 1] * S[0, 1] / S[0, 0]; T12 = D[1, 0] * S[1, 0] / S[1, 1]
print("stationary cov", S.round(4).tolist())
print("T(2->1) = a12 * s12 / s11 =", round(D[0, 1], 3), "*", round(S[0, 1], 4), "/", round(S[0, 0], 4), "=", round(T21, 4), " T(1->2) =", round(T12, 4))
dH1 = D[0, 0]; noise1 = 1.0 / (2 * S[0, 0])
Z1 = abs(dH1) + abs(T21) + abs(noise1)
print("self term dH1*/dt = a11 =", round(dH1, 3), " noise term = g11/(2 s11) =", round(noise1, 4), " normalizer Z1 =", round(Z1, 4), " tau(2->1) = T/Z1 =", round(T21 / Z1, 4))
A2 = np.array([[0.5, 0.3], [-0.3, 0.5]]); S2 = np.eye(2)
for _ in range(500): S2 = A2 @ S2 @ A2.T + np.eye(2)
print("rotation case A = [[0.5,0.3],[-0.3,0.5]]: s12 =", round(S2[0, 1], 6), "so T(2->1) = 0.3 * s12 / s11 =", round(0.3 * S2[0, 1] / S2[0, 0], 6), "although the Granger coefficient a12 = 0.3 is not zero")

print("== NCA CE-FDH (2026-11-20): 6 firm-years, x = min stressed CET1 (%), y = payout/RWA (%)")
x = np.array([5.0, 6.0, 7.0, 8.0, 9.0, 10.0]); y = np.array([0.4, 0.2, 1.0, 0.6, 1.5, 0.9])
o = np.argsort(x); c = np.maximum.accumulate(y[o])
print("ceiling c(x) = max y among x_k <= x:", dict(zip(x[o].tolist(), c.tolist())))
edges = np.append(x[o], x.max()); zone = float(np.sum((y.max() - c) * np.diff(edges)))
scope = float((x.max() - x.min()) * (y.max() - y.min()))
print("empty zone =", round(zone, 3), " scope =", round(scope, 3), " effect size d = zone/scope =", round(zone / scope, 3))
need = {v: float(x[o][np.argmax(c >= v)]) for v in [0.5, 1.0, 1.5]}
print("bottleneck: payout >= v needs x >=", need, " Pearson r =", round(float(np.corrcoef(x, y)[0, 1]), 3))

print("== ICCF (2026-11-22): driver x at t = 0..9 (step 1); response y sampled at t = 0.5, 2.5, ..., 8.5 equals x delayed by 2 (linear interpolation)")
tx = np.arange(10.0); xv = np.array([0, 1, 3, 2, 4, 6, 5, 7, 6, 8], float)
ty = np.arange(0.5, 9.0, 2.0); yv = np.interp(ty - 2.0, tx, xv)
def r_side(tA, A, tB, B, tau):
    # interpolate B at tA + tau, keep points inside B's span, Pearson r
    s = tA + tau; ok = (s >= tB.min()) & (s <= tB.max())
    return float(np.corrcoef(A[ok], np.interp(s[ok], tB, B))[0, 1]), int(ok.sum())
for tau in [0.0, 1.0, 2.0, 3.0]:
    r1, n1 = r_side(tx, xv, ty, yv, tau); r2, n2 = r_side(ty, yv, tx, xv, -tau)
    print(f"tau={tau}: r(x(t), y(t+tau) interp) = {r1:.3f} (n={n1}); r(y(t), x(t-tau) interp) = {r2:.3f} (n={n2}); ICCF = mean = {(r1 + r2) / 2:.3f}")

print("== L-moments, discordancy, heterogeneity (2026-11-22): one site x = (0.9, 1.0, 1.1, 1.4)")
xs = np.sort(np.array([0.9, 1.0, 1.1, 1.4])); n = len(xs); i = np.arange(n)
b0 = xs.mean(); b1 = np.sum(i / (n - 1) * xs) / n; b2 = np.sum(i * (i - 1) / ((n - 1) * (n - 2)) * xs) / n
l1, l2, l3 = b0, 2 * b1 - b0, 6 * b2 - 6 * b1 + b0
print("b0, b1, b2 =", round(b0, 4), round(b1, 4), round(b2, 4), " l1 =", round(l1, 4), " l2 =", round(l2, 4), " l3 =", round(l3, 4), " L-CV t = l2/l1 =", round(l2 / l1, 4), " L-skew t3 =", round(l3 / l2, 4))
print("check: l2 = half the mean |xi - xj| over pairs =", round(np.mean([abs(a - b) for k, a in enumerate(xs) for b in xs[k + 1:]]) / 2, 4))
u = np.array([[0.10, 0.0, 0.10], [0.05, 0.1, 0.12], [0.08, -0.1, 0.11], [0.06, 0.05, 0.10], [0.20, 0.3, 0.15]])  # (t, t3, t4) for 5 sites
d = u - u.mean(0); A = d.T @ d
Di = len(u) / 3 * np.einsum("ij,jk,ik->i", d, np.linalg.inv(A), d)
print("five sites (t, t3, t4):", u.tolist(), " D_i =", Di.round(3).tolist(), " sum =", round(Di.sum(), 3), "(always = N) max possible D_i = (N-1)/3 =", round((len(u) - 1) / 3, 3))
nrec = np.array([5, 5, 5, 5, 5]); tR = np.sum(nrec * u[:, 0]) / nrec.sum()
V = np.sqrt(np.sum(nrec * (u[:, 0] - tR) ** 2) / nrec.sum())
print("regional L-CV tR =", round(tR, 4), " observed dispersion V =", round(V, 4), " H1 = (V - mean V_sim) / sd V_sim, with V_sim from a kappa fitted to the regional L-moments (not run in the toy)")

print("== codyn: 3 dealers x 4 quarters, raw volumes A=(10,12,14,16), B=(5,6,7,8), C=(8,7,6,5)")
Xc = np.array([[10, 5, 8], [12, 6, 7], [14, 7, 6], [16, 8, 5]], float)
def svar(x): return float(np.var(x, ddof=1))
tot = Xc.sum(1); vr = svar(tot) / sum(svar(Xc[:, i]) for i in range(3))
print("totals", tot.tolist(), "var(total)", round(svar(tot), 3), "sum of vars", round(sum(svar(Xc[:, i]) for i in range(3)), 3), "VR", round(vr, 3))
Sh = Xc / tot[:, None]; tsh = Sh.sum(1)
print("shares", Sh.round(3).tolist(), "VR on shares: var(total share)", round(svar(tsh), 12), "=> VR = 0")
rk = np.array([np.argsort(np.argsort(-r)) + 1 for r in Xc])
print("ranks (1 = largest) per quarter", rk.tolist(), "rank shifts per step", [float(np.abs(rk[t + 1] - rk[t]).mean()) for t in range(3)])
D = lambda a, b: float(np.sqrt(((Sh[a] - Sh[b]) ** 2).sum()))
lags = [(j - i, D(i, j)) for i in range(4) for j in range(i + 1, 4)]
lg = np.array([l for l, _ in lags], float); dd = np.array([d for _, d in lags])
print("share distances by lag", [(l, round(d, 4)) for l, d in lags], "rate of change (OLS slope)", round(float(np.polyfit(lg, dd, 1)[0]), 4))

print("== Partial information decomposition, Gaussian (2026-11-23): corr(T,SCB) = a = -0.2, corr(T,dd) = c = -0.4, corr(SCB,dd) = b = 0.9")
a, c, b = -0.2, -0.4, 0.9
I = lambda r2: 0.5 * np.log2(1 / (1 - r2))
R2_1, R2_2 = a * a, c * c
R2_12 = (a * a + c * c - 2 * a * b * c) / (1 - b * b)
I1, I2, I12 = I(R2_1), I(R2_2), I(R2_12)
print("R2: SCB", round(R2_1, 4), " dd", round(R2_2, 4), " both", round(R2_12, 4), " -> bits I1 =", round(I1, 4), " I2 =", round(I2, 4), " I12 =", round(I12, 4))
red = min(I1, I2); print("MMI: redundancy = min =", round(red, 4), " unique SCB =", round(I1 - red, 4), " unique dd =", round(I2 - red, 4), " synergy = I12 - max =", round(I12 - max(I1, I2), 4))
bS, bD = (a - b * c) / (1 - b * b), (c - b * a) / (1 - b * b)
print("OLS standardized betas: SCB", round(bS, 3), " dd", round(bD, 3), "(SCB flips to positive);  commonality: unique SCB", round(R2_12 - R2_2, 4), " unique dd", round(R2_12 - R2_1, 4), " common", round(R2_1 + R2_2 - R2_12, 4))
t7 = 0.5 * np.log2((1 - a * a * c * c) / ((1 - a * a) * (1 - c * c)))
u1 = min(I1, t7 - I2, I12 - I2); u2 = min(I2, t7 - I1, I12 - I1); rd = I1 - u1
print("Idep (Kay & Ince 2018): unique SCB =", round(u1, 4), " unique dd =", round(u2, 4), " redundancy =", round(rd, 4), " synergy =", round(I12 - u1 - u2 - rd, 4))
print("zero-synergy line b = a/c =", round(a / c, 3), "; with b = 0.9 the weak source (SCB) has partial corr with T given dd =", round((a - b * c) / np.sqrt((1 - b * b) * (1 - c * c)), 3))

print("== Phase slope index (2026-11-24): two series, three neighbouring frequency bins; coherency C(f) = |C| e^{i phi}")
mag = np.array([0.8, 0.8, 0.7]); phi = np.array([0.20, 0.50, 0.80])
C = mag * np.exp(1j * phi)
terms = [np.imag(np.conj(C[k]) * C[k + 1]) for k in range(2)]
print("phase rises 0.30 rad per bin -> terms Im(C*(f)C(f+df)) =", [round(float(t), 4) for t in terms], " PSI =", round(float(sum(terms)), 4), "(positive: first series leads)")
print("same magnitudes, zero phase (instantaneous mixing): PSI =", round(float(sum(np.imag(np.conj(m1) * m2) for m1, m2 in [(0.8, 0.8), (0.8, 0.7)])), 4))
print("delay check: y2(t) = y1(t - tau), tau = 2 steps; phase = 2*pi*f*tau; bins f = 0.05, 0.10, 0.15 -> phase", [round(2 * math.pi * f * 2, 4) for f in (0.05, 0.10, 0.15)], " slope per bin", round(2 * math.pi * 0.05 * 2, 4), "rad = 2 pi df tau")

print("== Extreme deconvolution (2026-11-25): one underlying Gaussian N(m, V); four programs' changes x_i with their own noise variances s_i^2")
x = np.array([-0.20, 0.00, 0.10, 0.40]); s2 = np.array([0.01, 0.0025, 0.0025, 0.04])
print("x =", x.tolist(), " s^2 =", s2.tolist())
print("plain variance of x (what a Gaussian mixture would call spread):", round(float(np.var(x)), 5), " minus mean noise (moments):", round(float(np.var(x) - s2.mean()), 5))
m, V = x.mean(), max(np.var(x) - s2.mean(), 1e-4)
for it in range(2000):   # XD EM for K = 1, d = 1 (Bovy et al. 2011, eqs. for b_i, B_i)
    b = m + V / (V + s2) * (x - m); B = V - V * V / (V + s2)
    m_new = b.mean(); V_new = np.mean((b - m_new) ** 2 + B)
    if abs(m_new - m) + abs(V_new - V) < 1e-14: break
    m, V = m_new, V_new
w = 1 / (V + s2)
print("XD fixed point after", it, "iterations: m =", round(float(m), 5), " V =", round(float(V), 5), " (check: m equals the 1/(V+s^2)-weighted mean", round(float((w * x).sum() / w.sum()), 5), ")")
print("shrinkage factors V/(V+s^2) =", (V / (V + s2)).round(3).tolist(), " deconvolved b_i =", (m + V / (V + s2) * (x - m)).round(4).tolist())
sig, tau = 0.10, 0.10
print("MA(1) noise in consecutive changes: level noise sd sigma =", sig, ", true changes independent with sd tau =", tau,
      "-> noise cov [[2s2, -s2], [-s2, 2s2]], observed corr of consecutive changes =", round(-sig**2 / (tau**2 + 2 * sig**2), 4))

print("== CoDa payout composition: NI=100, firms (D,B,R) = (30,20,50), (10,40,50), (20,0,80)")
firms = [(30, 20, 50), (10, 40, 50), (20, 0, 80)]
for Dv, Bv, Rv in firms:
    P = Dv + Bv
    ratio_pay = P / 100
    b1_c = math.log(P / Rv)
    if Dv > 0 and Bv > 0:
        ilr1 = math.sqrt(2 / 3) * math.log(math.sqrt(Dv * Bv) / Rv)
        b2_c = math.log(Dv / Bv)
        ilr2 = b2_c / math.sqrt(2)
        print((Dv, Bv, Rv), "payout/NI", ratio_pay, "ln(P/R)", round(b1_c, 3), "ilr1", round(ilr1, 3),
              "ln(D/B)", round(b2_c, 3), "ilr2", round(ilr2, 3))
    else:
        print((Dv, Bv, Rv), "payout/NI", ratio_pay, "ln(P/R)", round(b1_c, 3), "ln(D/B) undefined: essential zero (B = 0), handled by the zero pattern, not by replacing 0")
rng_ = np.random.default_rng(0)
Pp = np.exp(rng_.normal(0, 1, (200000, 3))); Ss = Pp / Pp.sum(1, keepdims=True)
print("closure: three independent equal-variance parts, raw share correlation corr(S1,S2) =", round(float(np.corrcoef(Ss[:, 0], Ss[:, 1])[0, 1]), 3), "(theory -0.5)")

print("== Wavelet synchrony (wsyn, 2026-12-01): phasor mean field at one time and timescale")
ang = np.array([0.2, 0.4, 2.0])
pm = np.exp(1j * ang).mean()
print("three series' wavelet phases (rad):", ang.tolist(), "-> phasor mean |mean e^{i theta}| =", round(float(abs(pm)), 4), "; if the third were at 0.6 rad:", round(float(abs(np.exp(1j * np.array([0.2, 0.4, 0.6])).mean())), 4), "; evenly spread (0, 2pi/3, 4pi/3):", round(float(abs(np.exp(1j * np.array([0, 2 * np.pi / 3, 4 * np.pi / 3])).mean())), 4))
print("random phases, N = 12 series: expected |phasor mean| about sqrt(pi/(4N)) =", round(math.sqrt(math.pi / (4 * 12)), 4), "(Rayleigh mean; why chance synchrony is not 0)")
tt = np.arange(1, 241)
slow = np.sin(2 * np.pi * tt / 52); fast = np.sin(2 * np.pi * tt / 8)
ya, yb = slow + fast, slow - fast
print("two series: a = slow(52) + fast(8), b = slow - fast; Pearson corr(a, b) =", round(float(np.corrcoef(ya, yb)[0, 1]), 3), "(slow in phase, fast in anti-phase: they cancel)")
import importlib.util, os
_sp = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'runs', '2026-12-01', 'wsyn', 'wsynpy.py')
if os.path.exists(_sp):
    _spec = importlib.util.spec_from_file_location('wsynpy', _sp); _ws = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_ws)
    v, ts = _ws.wpmf(np.vstack([ya, yb]), scale_min=2, scale_max_input=80)
    for lo, hi in [(6, 10), (40, 64)]:
        m = (ts >= lo) & (ts <= hi)
        print(f"  wsyn phasor mean field, time-averaged, timescales {lo}-{hi}:", round(float(np.nanmean(np.abs(v[:, m]))), 3))
rng_ = np.random.default_rng(1)
a_, rho_ = 0.6, 0.5
E = rng_.multivariate_normal([0, 0], [[1, rho_], [rho_, 1]], 200000)
X_ = np.zeros_like(E)
for t_ in range(1, len(E)): X_[t_] = a_ * X_[t_ - 1] + E[t_]
print("Moran (1953): two AR(1) populations, a = 0.6, shared-noise correlation 0.5 -> population correlation", round(float(np.corrcoef(X_[1000:, 0], X_[1000:, 1])[0, 1]), 3), "(theory: equals the noise correlation, 0.5)")

print("== DD-SIMCA (2026-12-06): one-class acceptance rule with data-driven degrees of freedom")
# Decision rule with Nh = Nq = 1, so Nf = 2 and the chi-square(2) 95% quantile is exactly -2 ln 0.05.
cut2 = -2 * math.log(0.05)
I_ = 683; clo = 0.99 ** (1 / I_); out2 = -2 * math.log(1 - clo)
print("Nh = Nq = 1 -> extreme cut F* = chi2_0.95(2) = -2 ln 0.05 =", round(cut2, 3), "; outlier cut with I = 683, gamma = 0.01:", round(out2, 3))
for name, hh, qq in [("typical program", 2.0, 0.5), ("big but on-pattern", 5.5, 0.3), ("off-pattern (vendor-like)", 0.2, 6.0)]:
    Fv = 1 * hh + 1 * qq
    print(f"  {name}: h/h0 = {hh}, q/q0 = {qq} -> F = {Fv:.1f} ->", "reject" if Fv > cut2 else "accept", "; larger part:", "orthogonal (q)" if qq > hh else "score (h)")
# Method of moments for the scale and DoF of a distance, and the masking effect of a few extreme members.
def mom(u):
    u = np.asarray(u, float); u0 = u.mean(); v = u.var(ddof=1); return u0, max(1, round(2 * u0 * u0 / v))
def wh(p_z, N):  # Wilson-Hilferty chi-square quantile (approximate)
    return N * (1 - 2 / (9 * N) + p_z * math.sqrt(2 / (9 * N))) ** 3
base = [0.3, 0.5, 0.6, 0.7, 0.8, 0.9, 0.9, 1.0, 1.0, 1.1, 1.1, 1.2, 1.2, 1.3, 1.4, 1.5, 1.6, 1.8, 2.0, 2.1]
q0, Nq = mom(base)
print("20 members' q: q0 =", round(q0, 3), ", Nq = round(2 q0^2 / var) =", Nq, "; 95% cut on raw q ~ q0 chi2_0.95(Nq)/Nq =", round(q0 * wh(1.6449, Nq) / Nq, 2), "(Wilson-Hilferty)")
q0m, Nqm = mom(base + [9, 10, 12, 14])
print("add 4 extreme members (q = 9, 10, 12, 14): q0 =", round(q0m, 3), ", Nq =", Nqm, "; cut on raw q ~", round(q0m * wh(1.6449, Nqm) / Nqm, 2), "-> a q = 3.0 program is now accepted (masking)")

print("== GDM (2026-12-07): generalized dissimilarity model on a 3-site toy")
# Bray-Curtis between two compositions given as shares (sum to 1): BC = sum|a-b| / sum(a+b) = sum|a-b| / 2
a_, b_ = np.array([0.6, 0.3, 0.1]), np.array([0.4, 0.4, 0.2])
print("Bray-Curtis of shares (0.6,0.3,0.1) vs (0.4,0.4,0.2) =", round(float(np.abs(a_ - b_).sum() / (a_ + b_).sum()), 3))
# A monotone transform f (piecewise-linear stand-in for the I-spline sum): slope 0.1 below x = 1, 0.5 above.
f_ = lambda x: 0.1 * min(x, 1) + 0.5 * max(x - 1, 0)
b0 = 0.05; xs = {"A": 0.0, "B": 1.0, "C": 2.0}
for i_, j_ in [("A", "B"), ("B", "C"), ("A", "C")]:
    eta = b0 + abs(f_(xs[j_]) - f_(xs[i_]))
    print(f"  pair {i_}{j_}: |dx| = {abs(xs[j_]-xs[i_]):.0f}, eta = b + |f(x_i) - f(x_j)| = {eta:.2f}, predicted d = 1 - exp(-eta) = {1 - math.exp(-eta):.3f}")
print("  same |dx| = 1 for AB and BC, but turnover differs (0.139 vs 0.423): the rate f'(x) changes along the gradient; a Mantel/linear fit forces one slope")
# Pseudo-replication: n sites give n(n-1)/2 pairs. With d_ij = u_i + u_j + e_ij, mean over pairs = (2/n) sum u_i + mean e, so Var = 4 Var(u)/n + 2 Var(e)/(n(n-1))
n_ = 92; print("n = 92 months ->", n_ * (n_ - 1) // 2, "month pairs; with a site effect u (Var 1) and pair noise e (Var 1), Var(mean pair d) =",
      round(4 / n_ + 2 / (n_ * (n_ - 1)), 5), "vs", round(2 / (n_ * (n_ - 1)), 6), "if pairs were independent")
rng_g = np.random.default_rng(7); U = rng_g.normal(size=(20000, n_)); I_, J_ = np.triu_indices(n_, 1)
mpd = np.array([(u[I_] + u[J_]).mean() for u in U[:4000]]) + rng_g.normal(0, math.sqrt(2 / (n_ * (n_ - 1))), 4000)
print("  simulated Var(mean pair d) over 4,000 draws =", round(float(mpd.var()), 5))
# Circular shift of a trending series creates a jump at the wrap point
tr_ = np.arange(12.0); sh = np.roll(tr_, 4)
print("trending series 0..11, circularly shifted by 4:", sh.astype(int).tolist(), "-> one jump of", int(sh[4] - sh[3]), "where every other step is +1")
print("  for a random walk the wrap jump is (first - last) value, sd = sqrt(n - 1) steps =", round(math.sqrt(91), 2), "steps at n = 92")

# ===================== Budyko-Fu (2026-12-08) =====================
print("== Budyko-Fu (2026-12-08): supply/demand curve on a 3-bank toy")
from scipy.optimize import brentq as _brentq
def _fu(phi, w): return 1 + phi - (1 + phi**w) ** (1 / w)
def _dfu(phi, w): return 1 - phi**(w - 1) * (1 + phi**w) ** (1 / w - 1)
for name, ni, h in [("A (headroom-limited)", 100, 50), ("B (in between)", 100, 150), ("C (earnings-limited)", 100, 400)]:
    phi = h / ni
    print(f"  bank {name}: NI = {ni}, headroom H = {h} -> phi = {phi:.2f}; envelope min(1,phi) = {min(1,phi):.2f};"
          f" Fu(phi; w=2.6) = {_fu(phi,2.6):.3f}; dy/dphi = {_dfu(phi,2.6):.3f}")
print("  hand check at phi = 1, w = 2: 1 + 1 - 2^(1/2) =", round(2 - 2**0.5, 4), "| code:", round(_fu(1.0, 2.0), 4))
w_i = _brentq(lambda w: _fu(1.5, w) - 0.55, 1.0001, 200)
print(f"  implied w for a bank at (phi 1.5, y 0.55): {w_i:.3f}")
c = _fu(2.0, w_i) - 0.55; b = 0.70 - _fu(2.0, w_i)
print(f"  it moves to (phi 2.0, y 0.70): change 0.150 = along-curve {c:.3f} + off-curve {b:.3f}  (Wang-Hejazi split)")
print("  a linear fit y = a + 0.02 phi would call the along-curve part 0.02 x 0.5 =", round(0.02*0.5, 3), "and the rest 'behaviour'")

# ===================== dc-CA / fourth-corner (2026-12-09) =====================
print("== dc-CA / fourth-corner (2026-12-09): 3 years x 4 programs toy")
import itertools as _it
_Y = np.array([[10, 5, 20, 15], [14, 6, 19, 15], [20, 8, 18, 14]], float)  # rows 2023-2025; cols A, B, C, D ($M)
_t = np.array([2023., 2024., 2025.]); _z = np.array([1., 1., 0., 0.])          # z = description mentions AI
_P = _Y / _Y.sum(); _pi = _P.sum(1); _pk = _P.sum(0)
def _ws(v, w): m = (w * v).sum(); return (v - m) / np.sqrt((w * (v - m) ** 2).sum())
_tt, _zz = _ws(_t, _pi), _ws(_z, _pk)
_r = float(_tt @ _P @ _zz)
_cwm = (_P @ _z) / _pi; _snc = (_t @ _P) / _pk
print("  year totals", _Y.sum(1).tolist(), "-> site weights p_i+ =", np.round(_pi, 4).tolist())
print("  CWM of z by year (share of spend on AI-mentioning programs) =", np.round(_cwm, 4).tolist())
print("  SNC (spend-weighted mean year) by program A..D =", np.round(_snc, 4).tolist())
print(f"  fourth-corner r = sum_ik p_ik t~_i z~_k = {_r:.4f}")
print(f"  community route: sum_i p_i+ t~_i CWM(z~)_i = {float((_pi * _tt * ((_P @ _zz) / _pi)).sum()):.4f}; species route: sum_k p_+k z~_k SNC(t~)_k = {float((_pk * _zz * ((_tt @ _P) / _pk)).sum()):.4f}")
_rs = [float(_ws(_t[list(p)], _pi) @ _P @ _zz) for p in _it.permutations(range(3))]
print("  all 3! = 6 year permutations give r =", [round(x, 4) for x in _rs], "-> site-level p =", sum(abs(x) >= abs(_r) - 1e-12 for x in _rs), "/ 6")
for n_ in (3, 4, 5, 6, 8):
    print(f"  floor of the site-level p with n = {n_} years and one linear year gradient: 2/{n_}! = {2 / math.factorial(n_):.4f}")
_rw = np.cumsum(np.random.default_rng(20261209).standard_normal((200000, 6)), axis=1)
_tc = np.arange(6.) - 2.5; _rr = ((_rw - _rw.mean(1, keepdims=True)) @ _tc) / (np.linalg.norm(_rw - _rw.mean(1, keepdims=True), axis=1) * np.linalg.norm(_tc))
print(f"  random walks of length 6 (200,000 draws, no trend): share with |corr(walk, year)| >= 0.9 = {float((np.abs(_rr) >= 0.9).mean()):.3f}; >= 0.95 = {float((np.abs(_rr) >= 0.95).mean()):.3f}")
_perm6 = np.array(list(_it.permutations(range(6)))); _x = np.arange(6.)
_rp = np.array([np.corrcoef(_x[p], _tc)[0, 1] for p in _perm6])
print(f"  for comparison, year-permutation null: share of the 720 orderings of a perfectly linear series with |corr| >= 0.9 = {float((np.abs(_rp) >= 0.9 - 1e-12).mean()):.4f}")
