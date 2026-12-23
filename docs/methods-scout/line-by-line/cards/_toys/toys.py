"""Every number shown in the Line-by-line compliance method pages' worked examples comes from here.
Run: python3 toys.py > toys_output.json   (deterministic, numpy/scipy/sklearn only, < 5 s)."""
import json, itertools, math
import numpy as np
from scipy import stats, optimize
from sklearn.isotonic import IsotonicRegression

T = {}
R = lambda x, k=3: round(float(x), k)

# ---- 1. conformal risk control: which policy clauses to cite for a requirement
rng = np.random.default_rng(1)
n, m = 20, 6; sc = []; ys = []
for _ in range(n):
    k = int(rng.integers(1, 4)); y = np.zeros(m, bool); y[rng.choice(m, k, replace=False)] = True
    s = np.where(y, rng.normal(.70, .17, m), rng.normal(.30, .17, m)).clip(0, 1); sc.append(s); ys.append(y)
sc, ys = np.array(sc), np.array(ys); alpha = 0.20
grid = np.round(np.arange(0.0, 1.0001, 0.05), 2)
fnr = {float(l): float(np.mean(1 - ((sc >= l) & ys).sum(1) / ys.sum(1))) for l in grid}
ok = [l for l in grid if n / (n + 1) * fnr[float(l)] + 1 / (n + 1) <= alpha]
lam = float(max(ok)); new = np.array([0.82, 0.64, 0.51, 0.33, 0.28, 0.12])
T['crc'] = dict(n=n, alpha=alpha, bound_needed=R((alpha - 1 / (n + 1)) * (n + 1) / n, 4),
                fnr_table={f'l{int(round(l*100))}': R(fnr[l]) for l in (0.3, 0.4, 0.45, 0.5, 0.55, 0.6)},
                lam=lam, new_scores=new.tolist(), set_idx=[int(i) + 1 for i in np.flatnonzero(new >= lam)],
                cos_sizes={f'l{int(round(l*100))}': int((new >= l).sum()) for l in (0.3, 0.4, 0.5, 0.6)})

# ---- 2. partial / unbalanced OT: requirement x control, unmatched mass
S = np.array([[.80, .30, .10, .20], [.20, .70, .60, .10], [.10, .15, .10, .20]])
def unb(C, a, b, eps, tau, it=2000):
    K = np.exp(-C / eps); u = np.ones(len(a)); v = np.ones(len(b)); f = tau / (tau + eps)
    for _ in range(it):
        u = (a / (K @ v)) ** f; v = (b / (K.T @ u)) ** f
    return u[:, None] * K * v[None, :]
a = np.ones(3); b = np.full(4, 0.75); Tm = unb(1 - S, a, b, 0.1, 0.5)
T['pot'] = dict(S=S.tolist(), plan=np.round(Tm, 3).tolist(), row_mass=np.round(Tm.sum(1), 3).tolist(),
                col_mass=np.round(Tm.sum(0), 3).tolist(), unmatched=np.round(1 - Tm.sum(1), 3).tolist())

# ---- 3. Dawid-Skene over 4 judges (LLM, NLI, keyword rule, junior reviewer), 16 items (1 = judge says 'covered')
rng = np.random.default_rng(3); n3 = 120; truth3 = (rng.random(n3) < 0.5).astype(int); acc3 = np.array([.95, .70, .60, .65])
V = np.array([[t if rng.random() < a_ else 1 - t for a_ in acc3] for t in truth3])
post = V.mean(1)
for _ in range(100):
    pi = post.mean()
    sens = (post[:, None] * V).sum(0) / post.sum(); spec = ((1 - post)[:, None] * (1 - V)).sum(0) / (1 - post).sum()
    sens, spec = sens.clip(.02, .98), spec.clip(.02, .98)
    lik1 = pi * np.prod(np.where(V == 1, sens, 1 - sens), 1); lik0 = (1 - pi) * np.prod(np.where(V == 1, 1 - spec, spec), 1)
    post = lik1 / (lik1 + lik0)
maj = (V.mean(1) > .5).astype(int); dsl = (post > .5).astype(int)
T['ds'] = dict(votes=V.tolist(), truth=truth3.tolist(), majority=maj.tolist(), post=np.round(post, 3).tolist(), ds_label=dsl.tolist(),
               maj_correct=int((maj == truth3).sum()), ds_correct=int((dsl == truth3).sum()), n=n3,
               sens=np.round(sens, 2).tolist(), spec=np.round(spec, 2).tolist(), prevalence=R(pi),
               n_ties=int((V.mean(1) == .5).sum()))

# ---- 4. prediction-powered inference: share of 2,000 requirements covered
rng = np.random.default_rng(4); N, nl = 2000, 60
truth = rng.random(N + nl) < 0.62
llm = np.where(truth, rng.random(N + nl) < 0.88, rng.random(N + nl) < 0.30).astype(float)
yl, fl, fu = truth[:nl].astype(float), llm[:nl], llm[nl:nl + N]
z = 1.96; classical = (yl.mean(), z * yl.std(ddof=1) / math.sqrt(nl))
rect = yl - fl; ppi = fu.mean() + rect.mean(); se = math.sqrt(fu.var(ddof=1) / N + rect.var(ddof=1) / nl)
T['ppi'] = dict(N=N, n=nl, llm_rate=R(fu.mean()), classical=R(classical[0]), classical_ci=[R(classical[0] - classical[1]), R(classical[0] + classical[1])],
                rectifier=R(rect.mean()), ppi=R(ppi), ppi_ci=[R(ppi - z * se), R(ppi + z * se)], true_rate=R(truth[nl:nl + N].mean()),
                width_ratio=R((2 * z * se) / (2 * classical[1]), 2))

# ---- 5. hypergeometric stopping test (Callaghan & Mueller-Hansen 2020)
def stoptest(r_seen, N_unseen, n_samp, k, tau=0.95):
    Ktar = math.ceil(r_seen * (1 - tau) / tau - 1e-9)
    while r_seen / (r_seen + Ktar) >= tau: Ktar += 1
    while Ktar > 0 and r_seen / (r_seen + Ktar - 1) < tau: Ktar -= 1
    return Ktar, float(stats.hypergeom.cdf(k, N_unseen, Ktar, n_samp))
rows = []
for r_seen in (40, 100):
    for ns in (100, 300, 600):
        Kt, p = stoptest(r_seen, 1000, ns, 0); rows.append(dict(r_seen=r_seen, n=ns, K_tar=Kt, p=R(p, 4), stop=p < 0.05))
T['stop'] = dict(rows=rows)

# ---- 6. conformal factuality: back off sub-claims of an obligation
rng = np.random.default_rng(6); n6 = 40; s_i = []
for _ in range(n6):
    ok_ = rng.random(4) < 0.75; sc_ = np.where(ok_, rng.normal(.75, .15, 4), rng.normal(.40, .20, 4)).clip(0, 1)
    s_i.append(sc_[~ok_].max() if (~ok_).any() else 0.0)
alpha6 = 0.10; q = float(np.sort(s_i)[min(n6 - 1, math.ceil((n6 + 1) * (1 - alpha6)) - 1)])
claims = [('encrypted at rest', .93), ('AES-256 or stronger', .81), ('keys rotated annually', .62), ('applies to backups', .47)]
T['cf'] = dict(n=n6, alpha=alpha6, tau=R(q), kept=[c for c, s in claims if s > q], dropped=[c for c, s in claims if s <= q], claims=claims)

# ---- 7. SummaC-style sentence-pair NLI matrix (claim sentences x policy sentences)
M = np.array([[.05, .91, .10, .02], [.08, .12, .64, .03], [.01, .03, .06, .09]])
T['summac'] = dict(M=M.tolist(), max_per_claim=M.max(1).round(2).tolist(), best_policy_sentence=(M.argmax(1) + 1).tolist(),
                   mean_of_max=R(M.max(1).mean()), min_of_max=R(M.max(1).min()), flat_mean=R(M.mean()))

# ---- 8. AlignScore-style chunk alignment: mean over claim sentences of max over context chunks
A = np.array([[.12, .88, .07], [.55, .09, .31]])  # 2 claim sentences x 3 chunks
T['align'] = dict(A=A.tolist(), per_sentence=A.max(1).tolist(), score=R(A.max(1).mean()), argmax_chunk=(A.argmax(1) + 1).tolist())

# ---- 9. calibration of an overconfident judge
rng = np.random.default_rng(9); nn = 4000
conf = rng.beta(5, 1.2, nn).clip(0.01, 0.995); lg = np.log(conf / (1 - conf)); ytrue = rng.random(nn) < 1 / (1 + np.exp(-0.7 * lg + 0.1))
ctr, cte = slice(0, 2000), slice(2000, 4000)
def ece(p, y, bins=10):
    idx = np.minimum((p * bins).astype(int), bins - 1); e = 0
    for b in range(bins):
        mk = idx == b
        if mk.any(): e += mk.mean() * abs(p[mk].mean() - y[mk].mean())
    return e
sig = lambda x: 1 / (1 + np.exp(-x))
nll = lambda T_: -np.mean(ytrue[ctr] * np.log(sig(lg[ctr] / T_)) + (1 - ytrue[ctr]) * np.log(1 - sig(lg[ctr] / T_)))
Tt = optimize.minimize_scalar(nll, bounds=(0.3, 10), method='bounded').x
iso = IsotonicRegression(out_of_bounds='clip').fit(conf[ctr], ytrue[ctr])
T['cal'] = dict(ece_raw=R(ece(conf[cte], ytrue[cte])), temp=R(Tt, 2), ece_temp=R(ece(sig(lg[cte] / Tt), ytrue[cte])), ece_iso=R(ece(iso.predict(conf[cte]), ytrue[cte])),
                stated_90_actual=R(ytrue[cte][(conf[cte] >= .9) & (conf[cte] < 1)].mean()), stated_90_mean=R(conf[cte][(conf[cte] >= .9)].mean()),
                example=dict(raw=0.95, temp=R(sig(math.log(.95 / .05) / Tt)), iso=R(iso.predict([0.95])[0])))

# ---- 10. selective classification: auto-decide where the calibrated judge is confident, guaranteed error
pc = sig(lg / Tt); pred = pc >= .5; correct = (pred == ytrue); conf2 = np.maximum(pc, 1 - pc)
cal_idx, te_idx = np.arange(0, 2000), np.arange(2000, 4000); delta, rstar = 0.05, 0.12
def cp_upper(k, nn_, d): return 1.0 if k == nn_ else stats.beta.ppf(1 - d, k + 1, nn_ - k)
best = None
for th in np.sort(np.unique(conf2[cal_idx]))[::-1]:
    acc = cal_idx[conf2[cal_idx] >= th]
    if len(acc) < 50: continue
    ub = cp_upper(int((~correct[acc]).sum()), len(acc), delta)
    if ub <= rstar: best = (float(th), len(acc), ub)
th = best[0]; tacc = te_idx[conf2[te_idx] >= th]
T['sel'] = dict(delta=delta, rstar=rstar, threshold=R(th), cal_accepted=best[1], cal_ub=R(best[2]), test_coverage=R(len(tacc) / len(te_idx)),
                test_risk=R((~correct[tacc]).mean()), overall_error=R((~correct[te_idx]).mean()))

# ---- 11. FDR gap detection: BH on conformal p-values for 'no coverage'
rng = np.random.default_rng(11); calmax = np.sort(rng.beta(6, 2.2, 60)); newmax = np.array([.92, .88, .31, .85, .22, .79, .90, .41, .83, .18, .87, .76, .52, .47, .93, .58])
pv = (1 + np.searchsorted(calmax, newmax, side='right')) / (len(calmax) + 1); o = np.argsort(pv); mm = len(pv); q_ = 0.10
kk = np.flatnonzero(pv[o] <= q_ * np.arange(1, mm + 1) / mm); flag = np.zeros(mm, bool)
if len(kk): flag[o[:kk.max() + 1]] = True
T['fdr'] = dict(cal_n=60, max_scores=newmax.tolist(), p=np.round(pv, 3).tolist(), flagged=(np.flatnonzero(flag) + 1).tolist(),
                bonferroni=(np.flatnonzero(pv <= q_ / mm) + 1).tolist(), naive_p05=(np.flatnonzero(pv <= .05) + 1).tolist(), q=q_)

# ---- 12. IRT 2PL: 5 judges x 14 requirements
rng = np.random.default_rng(12); th_true = np.array([1.4, 0.9, 0.2, -0.3, -1.0]); b_true = np.linspace(-1.8, 1.8, 14); a_true = np.where(np.arange(14) == 10, 0.15, 1.2)
Y = (rng.random((5, 14)) < 1 / (1 + np.exp(-a_true * (th_true[:, None] - b_true)))).astype(float)
def nll2(p):
    th, b, la = p[:5], p[5:19], p[19:]; a_ = np.exp(la); z_ = a_ * (th[:, None] - b); pr = 1 / (1 + np.exp(-z_)).clip(1e-9)
    pr = np.clip(pr, 1e-6, 1 - 1e-6); return -(Y * np.log(pr) + (1 - Y) * np.log(1 - pr)).sum() + 0.5 * (th ** 2).sum() + 0.5 * (b ** 2).sum() + 2.0 * (la ** 2).sum()
rs = optimize.minimize(nll2, np.zeros(5 + 14 + 14), method='L-BFGS-B'); th_h, b_h, a_h = rs.x[:5], rs.x[5:19], np.exp(rs.x[19:])
T['irt'] = dict(correct_share=np.round(Y.mean(1), 2).tolist(), theta=np.round(th_h - th_h.mean(), 2).tolist(), hardest=[int(i) + 1 for i in np.argsort(-b_h)[:3]],
                lowest_discrim=[(int(i) + 1, R(a_h[i], 2)) for i in np.argsort(a_h)[:2]], item_correct_counts=Y.sum(0).astype(int).tolist())

# ---- 13. data programming: moment solution for 3 conditionally independent +-1 labelling functions (regex rule, crosswalk lookup, LLM prompt), 60 items
rng = np.random.default_rng(13); n13 = 400; y13 = np.where(rng.random(n13) < .5, 1., -1.); a13 = np.array([.90, .72, .62])
L = np.column_stack([np.where(rng.random(n13) < a_, y13, -y13) for a_ in a13])
E = (L.T @ L) / n13; mu = []
for i_ in range(3):
    j_, k_ = [x for x in range(3) if x != i_]; mu.append(math.sqrt(max(E[i_, j_] * E[i_, k_] / E[j_, k_], 1e-6)))
mu = np.clip(mu, 0, .98); acc = (1 + mu) / 2; w = np.arctanh(mu); lab = np.sign(L @ w); lab[lab == 0] = 1
T['dp'] = dict(E=np.round(E, 3).tolist(), mu=np.round(mu, 3).tolist(), acc=np.round(acc, 3).tolist(), w=np.round(w, 3).tolist(), true_acc=a13.tolist(),
               label_model_acc=R((lab == y13).mean()), majority_acc=R((np.where(L.sum(1) == 0, 1, np.sign(L.sum(1))) == y13).mean()), best_single_acc=R(max((L[:, i_] == y13).mean() for i_ in range(3))), n_items=n13)

# ---- 14. submodular selection: which 2 controls to give the auditor / put in context
P = np.array([[.9, .1, .0, .3, .0], [.2, .8, .1, .0, .1], [.0, .7, .7, .1, .0], [.1, .0, .2, .8, .3], [.0, .1, .0, .2, .9], [.5, .0, .6, .0, .1]])
F = lambda S_: float(sum(1 - np.prod([1 - P[r, c] for c in S_]) for r in range(len(P)))) if S_ else 0.0
sel = []; gains = []
for _ in range(2):
    c = max([c for c in range(5) if c not in sel], key=lambda c: F(sel + [c]) - F(sel)); gains.append(R(F(sel + [c]) - F(sel))); sel.append(c)
opt = max(itertools.combinations(range(5), 2), key=lambda S_: F(list(S_)))
T['sub'] = dict(greedy=[c + 1 for c in sel], gains=gains, F_greedy=R(F(sel)), opt=[c + 1 for c in opt], F_opt=R(F(list(opt))), ratio=R(F(sel) / F(list(opt))), n_req=len(P),
                F_one=[R(F([c])) for c in range(5)])

# ---- 15. probabilistic argumentation: B = 'clause A satisfies requirement', X = amendment supersedes A, Y = amendment does not apply here
pA, pX, pY = .95, .80, .70; tot = 0.0
for A_, X_, Y_ in itertools.product([0, 1], repeat=3):
    pr = (pA if A_ else 1 - pA) * (pX if X_ else 1 - pX) * (pY if Y_ else 1 - pY)
    B_in = bool(A_) and ((not X_) or bool(Y_)); tot += pr * B_in
T['arg'] = dict(pA=pA, pX=pX, pY=pY, p_B=R(tot), naive=R(pA * (1 - pX)), grounded_all_present='B, Y in; X out')

# ---- 16. probabilistic soft logic: hierarchy consistency x_R <= min(x_R1, x_R2)
prior = np.array([.90, .40, .80]); wr = 3.0
def obj(x): return ((x - prior) ** 2).sum() + wr * (max(0, x[2] - x[0]) ** 2 + max(0, x[2] - x[1]) ** 2)
rs = optimize.minimize(obj, prior, bounds=[(0, 1)] * 3, method='L-BFGS-B')
T['psl'] = dict(prior=prior.tolist(), post=np.round(rs.x, 3).tolist(), w=wr, gap_before=R(prior[2] - prior[1]), gap_after=R(rs.x[2] - rs.x[1]))

# ---- 17. deontic typing: maintenance obligation needs a gap-free timeline
import datetime as dt
ev = [dt.date(2024, 1, 10), dt.date(2024, 12, 20), dt.date(2026, 1, 15)]; start, end = dt.date(2024, 1, 1), dt.date(2026, 6, 30)
pts = [start] + ev + [end]; gaps = [(pts[i + 1] - pts[i]).days for i in range(len(pts) - 1)]
T['deon'] = dict(events=[str(d) for d in ev], gaps=gaps, max_gap=max(gaps), limit=365, violated_gaps=[(str(pts[i]), str(pts[i + 1]), g) for i, g in enumerate(gaps) if g > 365],
                 n_events=len(ev))

# ---- 18. sparse OT rationale: 3 requirement sentences x 4 policy sentences, balanced OT, small eps
S18 = np.array([[.82, .20, .10, .15], [.15, .74, .20, .10], [.12, .18, .66, .24]]); Cc = 1 - S18
def sink(C, eps, it=3000):
    K = np.exp(-C / eps); a_ = np.full(3, 1 / 3); b_ = np.full(4, 1 / 4); u = np.ones(3); v = np.ones(4)
    for _ in range(it): u = a_ / (K @ v); v = b_ / (K.T @ u)
    return u[:, None] * K * v[None, :]
P18 = sink(Cc, 0.03)
T['rat'] = dict(P=np.round(P18, 3).tolist(), pairs=[(int(i) + 1, int(j) + 1, R(P18[i, j])) for i, j in zip(*np.where(P18 > 0.05))], nnz=int((P18 > .05).sum()),
                dense_nnz=int((sink(Cc, 1.0) > 0.05).sum()))

# ---- 19. Shapley attribution of clauses to a verdict (noisy-OR support of 3 clauses)
sup = {'P1': .70, 'P2': .55, 'P3': .20}; names = list(sup)
v = lambda S_: 1 - np.prod([1 - sup[c] for c in S_]) if S_ else 0.0
phi = {}
for c in names:
    others = [x for x in names if x != c]; tot = 0
    for r in range(len(others) + 1):
        for S_ in itertools.combinations(others, r):
            tot += math.factorial(r) * math.factorial(len(names) - r - 1) / math.factorial(len(names)) * (v(list(S_) + [c]) - v(list(S_)))
    phi[c] = R(tot)
T['shap'] = dict(full=R(v(names)), phi=phi, sum=R(sum(phi.values())), loo={c: R(v(names) - v([x for x in names if x != c])) for c in names})

# ---- 20. Fellegi-Sunter crosswalk link weights
m_ = dict(kw=.80, fam=.65, ref=.30); u_ = dict(kw=.05, fam=.10, ref=.01)
def w_(obs): return sum(math.log2(m_[k] / u_[k]) if o else math.log2((1 - m_[k]) / (1 - u_[k])) for k, o in obs.items())
pairs = {'A': dict(kw=1, fam=1, ref=1), 'B': dict(kw=1, fam=0, ref=0), 'C': dict(kw=0, fam=1, ref=0), 'D': dict(kw=0, fam=0, ref=0)}
T['fs'] = dict(m=m_, u=u_, agree_w={k: R(math.log2(m_[k] / u_[k]), 2) for k in m_}, disagree_w={k: R(math.log2((1 - m_[k]) / (1 - u_[k])), 2) for k in m_},
               weights={k: R(w_(o), 2) for k, o in pairs.items()}, pairs=pairs)


# ---- 21. kernel two-sample test (MMD) with witness: which theme does one side cover alone?
xs = np.array([0.10, 0.20, 0.30, 0.40, 0.50]); ys_ = np.array([0.15, 0.25, 0.35, 2.00, 2.10]); bw = 0.5
kf = lambda a, b: np.exp(-(a[:, None] - b[None, :]) ** 2 / (2 * bw ** 2))
def mmd2(a, b): return kf(a, a).mean() + kf(b, b).mean() - 2 * kf(a, b).mean()
obs = mmd2(xs, ys_); pool = np.concatenate([xs, ys_]); null = []
for idx in itertools.combinations(range(10), 5):
    msk = np.zeros(10, bool); msk[list(idx)] = True; null.append(mmd2(pool[msk], pool[~msk]))
null = np.array(null); grid21 = np.round(np.arange(0.0, 2.51, 0.25), 2)
wit = kf(grid21, ys_).mean(1) - kf(grid21, xs).mean(1)
T['mmd'] = dict(us=xs.tolist(), eu=ys_.tolist(), bw=bw, mmd2=R(obs, 4), n_perm=len(null), p=R((null >= obs - 1e-12).mean(), 4),
                rank=int((null >= obs - 1e-12).sum()), grid=grid21.tolist(), witness=np.round(wit, 3).tolist(),
                peak_at=float(grid21[int(np.argmax(wit))]), trough_at=float(grid21[int(np.argmin(wit))]))

# ---- 22. fused Gromov-Wasserstein (hard assignments): structure breaks a text tie
Mt = np.array([[0.10, 0.80, 0.80], [0.80, 0.30, 0.30], [0.80, 0.30, 0.30]])  # text cost EU i -> US j
C1 = np.array([[0, 1, 0], [1, 0, 0], [0, 0, 0]], float)  # EU: E2 cites E1, E3 standalone
C2 = np.array([[0, 1, 0], [1, 0, 0], [0, 0, 0]], float)  # US: U2 cites U1, U3 standalone
a22 = 0.5; res22 = {}
for perm in itertools.permutations(range(3)):
    txt = sum(Mt[i, perm[i]] for i in range(3)) / 3
    st = sum((C1[i, k] - C2[perm[i], perm[k]]) ** 2 for i in range(3) for k in range(3)) / 9
    res22[''.join(f'U{j + 1}' for j in perm)] = dict(text=R(txt), structure=R(st), fused=R((1 - a22) * txt + a22 * st))
best_txt = min(v['text'] for v in res22.values())
T['fgw'] = dict(M=Mt.tolist(), alpha=a22, perms=res22, text_ties=[k for k, v in res22.items() if v['text'] == best_txt],
                fused_best=min(res22, key=lambda k: res22[k]['fused']))

# ---- 23. Hohfeldian correlative join: same relation, opposite ends
CORREL = {'duty': 'right', 'right': 'duty', 'privilege': 'no-right', 'no-right': 'privilege',
          'power': 'liability', 'liability': 'power', 'immunity': 'disability', 'disability': 'immunity'}
us23 = [('U1', 'dealer', 'counterparty', 'duty', 'post margin'), ('U2', 'dealer', 'regulator', 'duty', 'report trades'),
        ('U3', 'counterparty', 'dealer', 'privilege', 'post margin')]
eu23 = [('E1', 'counterparty', 'dealer', 'right', 'post margin'), ('E2', 'dealer', 'regulator', 'duty', 'report trades'),
        ('E3', 'dealer', 'counterparty', 'no-right', 'post margin')]
def hjoin(u, x):  # same relation from the same bearer, or the correlative from the other party
    same = (u[1], u[2], u[3], u[4]) == (x[1], x[2], x[3], x[4])
    corr = (u[1], u[2], u[4]) == (x[2], x[1], x[4]) and CORREL[u[3]] == x[3]
    return 'same' if same else ('correlative' if corr else None)
T['hohfeld'] = dict(joins=[[u[0], x[0], hjoin(u, x)] for u in us23 for x in eu23 if hjoin(u, x)],
                    plain_joins=[[u[0], x[0]] for u in us23 for x in eu23 if hjoin(u, x) == 'same'])

# ---- 24. natural logic: join table computed from set semantics (brute force over a 4-element universe)
U24 = range(4); SUBS = [frozenset(s) for r in range(1, 4) for s in itertools.combinations(U24, r)]
def nrel(x, y):
    full = frozenset(U24)
    if x == y: return '≡'
    if x < y: return '⊏'
    if x > y: return '⊐'
    if not (x & y): return '^' if (x | y) == full else '|'
    return '‿' if (x | y) == full else '#'
RELS = ['≡', '⊏', '⊐', '^', '|', '‿', '#']
JOIN = {}
for x in SUBS:
    for y in SUBS:
        for z in SUBS:
            JOIN.setdefault((nrel(x, y), nrel(y, z)), set()).add(nrel(x, z))
def jn(a, b): return ''.join(r for r in RELS if r in JOIN[(a, b)])
edits24 = [['scope: all uncleared swaps → uncleared swaps with financial end users', '⊐'],
           ['actor: swap dealer → swap dealer', '≡'], ['deadline: within 1 business day → within 1 business day', '≡']]
acc = '≡'
for _, r in edits24: acc = jn(acc, r)
T['natlog'] = dict(edits=edits24, verdict=acc, j_fwd_fwd=jn('⊏', '⊏'), j_fwd_rev=jn('⊏', '⊐'), j_neg_neg=jn('^', '^'),
                   j_alt_neg=jn('|', '^'), j_fwd_alt=jn('⊏', '|'))

# ---- 25. two rules as Boolean functions: exact count of fact patterns where they disagree
F25 = ['dealer', 'above_threshold', 'eu_counterparty', 'cleared']
def us25(f): return f['dealer'] and f['above_threshold'] and not f['cleared']
def eu25(f): return f['above_threshold'] and not f['cleared'] and f['eu_counterparty']
dis25 = []
for bits in itertools.product([False, True], repeat=4):
    f = dict(zip(F25, bits))
    if us25(f) != eu25(f): dis25.append({k: int(v) for k, v in f.items()} | {'us': int(us25(f)), 'eu': int(eu25(f))})
T['solver'] = dict(facts=F25, n_patterns=16, n_disagree=len(dis25), share=R(len(dis25) / 16, 4), first=dis25[0],
                   us_only=sum(1 for d in dis25 if d['us']), eu_only=sum(1 for d in dis25 if d['eu']))

# ---- 26. permutation synchronization: four corpora (regulation, policy, procedure, code), three clauses each;
#      five pairwise maps agree, the regulation->code map swaps clauses 2 and 3; the cycles outvote it
from scipy.optimize import linear_sum_assignment as _lsa
def pm(p):
    M = np.zeros((3, 3)); M[p, range(3)] = 1; return M  # column a -> row p[a]
C26 = ['regulation', 'policy', 'procedure', 'code']
E26 = {(i, j): pm([0, 1, 2]) for i in range(4) for j in range(i + 1, 4)}
E26[(0, 3)] = pm([0, 2, 1])  # the one wrong existing map
W26 = np.eye(12)
for (i, j), P in E26.items():
    W26[j*3:(j+1)*3, i*3:(i+1)*3] = P; W26[i*3:(i+1)*3, j*3:(j+1)*3] = P.T
vals26, vecs26 = np.linalg.eigh(W26); U26 = vecs26[:, -3:]
def _sync(i, j):
    S = U26[j*3:(j+1)*3] @ U26[i*3:(i+1)*3].T; r, c = _lsa(-S)
    return [int(r[list(c).index(a)]) for a in range(3)]
fixed = _sync(0, 3)
flagged = [f"{C26[i]}->{C26[j]}" for (i, j), P in E26.items()
           if [int(np.argmax(P[:, a])) for a in range(3)] != _sync(i, j)]
bad_cycles = sum(1 for k in range(1, 3) if not np.allclose(E26[(k, 3)] @ E26[(0, k)], E26[(0, 3)]))
T['sync'] = dict(corpora=C26, noisy_reg_code=[0, 2, 1], synced_reg_code=fixed, flagged=flagged,
                 eig_top=[R(v, 3) for v in vals26[::-1][:4]], n_maps=len(E26),
                 bad_cycles_through_reg_code=bad_cycles, n_cycles_through_reg_code=2)

# ---- 27. concept-lattice gap vs nearest neighbour
A27 = ['fund', 'dealer', 'must', 'report', 'cross-border']
eu27 = {'E1': {'fund', 'must', 'report', 'cross-border'}, 'E2': {'dealer', 'must', 'report'}}
us27 = {'U1': {'fund', 'must', 'report'}, 'U2': {'dealer', 'must', 'report', 'cross-border'}, 'U3': {'fund', 'cross-border', 'must'}}
def jac(a, b): return len(a & b) / len(a | b)
T['fca'] = dict(eu={k: sorted(v) for k, v in eu27.items()}, us={k: sorted(v) for k, v in us27.items()},
                nn={k: R(max(jac(v, u) for u in us27.values()), 2) for k, v in eu27.items()},
                covered={k: [n for n, u in us27.items() if v <= u] for k, v in eu27.items()},
                pairs_covered=all(any({a, b} <= u for u in us27.values()) for a, b in itertools.combinations(sorted(eu27['E1']), 2)))

print(json.dumps(T, indent=1, default=str))
