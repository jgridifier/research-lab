"""C2 analysis: real judges (NLI, lexical, prior) + simulated judges, through the judge-agnostic layer."""
import json, os, time, collections
import numpy as np
from sklearn.metrics import f1_score
import judgefusion as jf
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
DATA = os.path.join(ROOT, 'data', 'contract-nli'); FE = os.path.join(ROOT, 'feats'); OUT = os.path.join(ROOT, 'outputs'); os.makedirs(OUT, exist_ok=True)
CL = {'Entailment': 0, 'Contradiction': 1, 'NotMentioned': 2}; K = 3
mf1 = lambda y, p: f1_score(y, p, average='macro', labels=[0, 1, 2])
t_start = time.time()
# ---------- J4 prior + per-hypothesis class prior from train ----------
tr = json.load(open(os.path.join(DATA, 'train.json')))
cnt = collections.defaultdict(lambda: np.ones(K))
for d in tr['documents']:
    for h, a in d['annotation_sets'][0]['annotations'].items(): cnt[h][CL[a['choice']]] += 1
prior_lab = {h: int(np.argmax(c)) for h, c in cnt.items()}; prior_vec = {h: c / c.sum() for h, c in cnt.items()}
def load(name): return json.load(open(os.path.join(FE, name + '.json')))['rows']
# ---------- thresholds from train subsample ----------
trf = load('train'); ytr = np.array([CL[r['gold']] for r in trf])
def nli_lab(rows, t): return np.array([0 if r['sE'] >= t and r['sE'] >= r['sC'] else 1 if r['sC'] >= t and r['sC'] > r['sE'] else 2 for r in rows])
t_nli = max(np.round(np.arange(0.3, 0.91, 0.05), 2), key=lambda t: mf1(ytr, nli_lab(trf, t)))
def lex_lab(rows, tau): return np.array([2 if r['bm25'] < tau else (1 if r['negpar'] else 0) for r in rows])
taus = np.quantile([r['bm25'] for r in trf], np.linspace(0.1, 0.9, 9)); tau = max(taus, key=lambda t: mf1(ytr, lex_lab(trf, t)))
def judges(rows):
    nl = nli_lab(rows, t_nli); lx = lex_lab(rows, tau); pr = np.array([prior_lab[r['hid']] for r in rows])
    Pn = np.array([[r['sE'], r['sC'], 1 - max(r['sE'], r['sC'])] for r in rows]); Pn = Pn / Pn.sum(1, keepdims=True)
    pi = np.array([prior_vec[r['hid']] for r in rows]); y = np.array([CL[r['gold']] for r in rows])
    return np.stack([nl, lx, pr], 1), Pn, pi, y, np.array([r['doc'] for r in rows])
NAMES = ['NLI', 'Lexical', 'Prior']
dev, test = load('dev'), load('test')
Ld, Pnd, pid, yd, _ = judges(dev); Lt, Pnt, pit, yt, docs_t = judges(test)
# ---------- fusion ----------
th = jf.confusions(Ld, yd, K)
Pb_d = jf.posterior(Ld, th, pid); Pb_t = jf.posterior(Lt, th, pit)
Lall = np.vstack([Ld, Lt]); Pds, th_ds = jf.fuse(Lall, K); Pds_t = Pds[len(yd):]
mv = lambda L: np.array([np.bincount(r, minlength=K).argmax() if np.bincount(r, minlength=K).max() > 1 else r[0] for r in L])
dev_f1 = {n: mf1(yd, Ld[:, j]) for j, n in enumerate(NAMES)}; best = max(dev_f1, key=dev_f1.get); bj = NAMES.index(best)
from sklearn.linear_model import LogisticRegression
def stackX(L, Pn, pi):
    oh = lambda v: np.eye(K)[v]; return np.hstack([Pn, oh(L[:, 1]), np.log(pi), oh(L[:, 0])])
st = LogisticRegression(C=1.0, max_iter=2000).fit(stackX(Ld, Pnd, pid), yd); Pst_t = st.predict_proba(stackX(Lt, Pnt, pit))
cal = jf.isotonic_toplabel(Pb_d, yd); Pc_d, Pc_t = cal(Pb_d), cal(Pb_t)
res = {'thresholds': {'t_nli': float(t_nli), 'tau_bm25': float(tau)}, 'best_single_real_judge_by_dev': best, 'dev_macroF1': dev_f1}
methods = {'NLI': Lt[:, 0], 'Lexical': Lt[:, 1], 'Prior': Lt[:, 2], 'MV': mv(Lt), 'DS (unsup.)': Pds_t.argmax(1), 'BDS': Pb_t.argmax(1), 'STACK': Pst_t.argmax(1)}
res['test'] = {m: {'macroF1': mf1(yt, p), 'acc': float((p == yt).mean())} for m, p in methods.items()}
# doc-clustered bootstrap of gain BDS - best single
rng = np.random.default_rng(20261210); ud = np.unique(docs_t); idx = {d: np.where(docs_t == d)[0] for d in ud}
g = []
for _ in range(2000):
    s = np.concatenate([idx[d] for d in rng.choice(ud, len(ud))]); g.append(mf1(yt[s], Pb_t.argmax(1)[s]) - mf1(yt[s], Lt[s, bj]))
gain = res['test']['BDS']['macroF1'] - res['test'][best]['macroF1']
res['K1'] = {'gain': gain, 'boot95': [float(np.quantile(g, .025)), float(np.quantile(g, .975))], 'pass': bool(gain >= 0.02 and np.quantile(g, .025) > 0)}
res['confusions_dev'] = {n: th[j].round(3).tolist() for j, n in enumerate(NAMES)}
# calibration
e = {'NLI raw': jf.ece(Pnt, yt), 'BDS raw': jf.ece(Pb_t, yt), 'BDS-cal': jf.ece(Pc_t, yt), 'STACK': jf.ece(Pst_t, yt)}
Tf, T = jf.temperature(Pnd, yd); e['NLI temp-scaled'] = jf.ece(Tf(Pnt), yt)
res['ECE'] = e; res['K2'] = {'pass': bool(e['BDS-cal'] <= 0.05 and e['BDS-cal'] < e['NLI raw'])}
# conformal
S = jf.conformal_sets(Pc_d, yd, Pc_t, 0.1); cov = S[np.arange(len(yt)), yt]
res['conformal'] = {'miscoverage': float(1 - cov.mean()), 'mean_set_size': float(S.sum(1).mean()), 'singletons': float((S.sum(1) == 1).mean()),
    'per_class_miscoverage': {c: float(1 - cov[yt == k].mean()) for c, k in CL.items()}}
res['K3'] = {'pass': bool(res['conformal']['miscoverage'] <= 0.12), 'set_size_le_1.5(reported)': bool(res['conformal']['mean_set_size'] <= 1.5)}
# selective
kap = jf.abstain_threshold(Pc_d, yd, 0.05); ans = Pc_t.max(1) >= kap
res['selective'] = {'kappa': float(kap), 'answer_rate': float(ans.mean()), 'selective_error': float((Pc_t.argmax(1) != yt)[ans].mean()) if ans.any() else None}
res['K4'] = {'pass': bool(ans.mean() >= 0.30 and res['selective']['selective_error'] <= 0.07)}
# PPI
def ppi_study(f, y, ns=(50, 100, 200), reps=2000, seed=1):
    r = np.random.default_rng(seed); truth = y.mean(); out = {}
    for n in ns:
        cp = cc = ct = 0; wp = []; wc = []; wt = []
        for _ in range(reps):
            s = r.choice(len(y), n, replace=False)
            lo, hi = jf.coverage_interval(f, y[s], f[s]); cp += lo <= truth <= hi; wp.append(hi - lo)
            lo, hi = jf.coverage_interval(f, y[s], f[s], tuned=True); ct += lo <= truth <= hi; wt.append(hi - lo)
            lo, hi = jf.classical_interval(y[s]); cc += lo <= truth <= hi; wc.append(hi - lo)
        out[n] = {'cov_ppi': cp / reps, 'cov_ppi++': ct / reps, 'cov_classical': cc / reps, 'width_ppi': float(np.mean(wp)), 'width_ppi++': float(np.mean(wt)), 'width_classical': float(np.mean(wc)), 'ratio': float(np.mean(wp) / np.mean(wc))}
    return {'truth': float(truth), 'by_n': out}
ppi = ppi_study(Pc_t[:, 0], (yt == 0).astype(float)); res['PPI'] = ppi
res['K5'] = {'pass': bool(all(v['cov_ppi'] >= 0.87 for v in ppi['by_n'].values()))}; res['K6'] = {'pass': bool(ppi['by_n'][100]['ratio'] <= 0.80)}
# nulls
shuf = load('test_shuf'); Ls, _, pis, ys, _ = judges(shuf); Pbs = jf.posterior(Ls, th, pis)
res['N1'] = {'BDS_macroF1_shuffled_docs': mf1(ys, Pbs.argmax(1)), 'Prior_macroF1': mf1(ys, Ls[:, 2])}
res['K7'] = {'pass': bool(res['N1']['BDS_macroF1_shuffled_docs'] <= res['N1']['Prior_macroF1'] + 0.05)}
yperm = np.random.default_rng(11).permutation(yd); th_p = jf.confusions(Ld, yperm, K)
res['N2'] = {'BDS_macroF1_shuffled_dev_labels': mf1(yt, jf.posterior(Lt, th_p, pit).argmax(1))}
res['K8'] = {'pass': bool(res['N2']['BDS_macroF1_shuffled_dev_labels'] <= res['test']['BDS']['macroF1'] - 0.10)}
res['retrieval_recall@3'] = float(np.mean([r['rec3'] for r in test if r['rec3'] is not None]))
res['stats_layer_seconds_real'] = time.time() - t_start
# ---------- simulation ----------
def sim_judges(y, accs, rho, over, rng):
    n = len(y); shared_u = rng.random(n); shared_w = rng.integers(1, K, n)
    labs, probs = [], []
    for a, o in zip(accs, over):
        u = np.where(rng.random(n) < rho, shared_u, rng.random(n)); w = np.where(rng.random(n) < rho, shared_w, rng.integers(1, K, n))
        l = np.where(u < a, y, (y + w) % K); c = 0.97 if o else a
        P = np.full((n, K), (1 - c) / (K - 1)); P[np.arange(n), l] = c; labs.append(l); probs.append(P)
    return np.stack(labs, 1), probs
sim = []; rng = np.random.default_rng(20261210); t1 = time.time()
cells = [(k, 'equal', a, rho) for k in (3, 5) for a in (0.6, 0.7, 0.8) for rho in (0, 0.3, 0.6)] + [(k, 'strong+weak', None, rho) for k in (3, 5) for rho in (0, 0.3, 0.6)]
for k, kind, a, rho in cells:
    accs = [a] * k if kind == 'equal' else [0.85] + [0.65] * (k - 1); over = [False] * k if kind == 'equal' else [True] + [False] * (k - 1)
    gflat = []; gains, eces_b, eces_s, mis, ppi_cov, ppi_ratio = [], [], [], [], [], []
    for rep in range(100):
        Ld_s, _ = sim_judges(yd, accs, rho, over, rng); Lt_s, Pt_s = sim_judges(yt, accs, rho, over, rng)
        th_s = jf.confusions(Ld_s, yd, K); Pd = jf.posterior(Ld_s, th_s, pid); Pt = jf.posterior(Lt_s, th_s, pit)
        bj_s = int(np.argmax([mf1(yd, Ld_s[:, j]) for j in range(k)]))
        gains.append(mf1(yt, Pt.argmax(1)) - mf1(yt, Lt_s[:, bj_s]))
        gflat.append(mf1(yt, jf.posterior(Lt_s, th_s, np.ones(K) / K).argmax(1)) - mf1(yt, Lt_s[:, bj_s]))
        c_s = jf.isotonic_toplabel(Pd, yd); Pdc, Ptc = c_s(Pd), c_s(Pt)
        eces_b.append(jf.ece(Ptc, yt)); eces_s.append(jf.ece(Pt_s[0], yt))
        S_s = jf.conformal_sets(Pdc, yd, Ptc, 0.1); mis.append(1 - S_s[np.arange(len(yt)), yt].mean())
        if rep < 20:
            pp = ppi_study(Ptc[:, 0], (yt == 0).astype(float), ns=(100,), reps=200, seed=rep)['by_n'][100]; ppi_cov.append(pp['cov_ppi']); ppi_ratio.append(pp['ratio'])
    sim.append(dict(K=k, kind=kind, acc=a, rho=rho, gain=float(np.mean(gains)), gain_sd=float(np.std(gains)), gain_flat_prior=float(np.mean(gflat)), ece_bds_cal=float(np.mean(eces_b)), ece_judge0_raw=float(np.mean(eces_s)),
                    miscoverage=float(np.mean(mis)), ppi_cov100=float(np.mean(ppi_cov)), ppi_ratio100=float(np.mean(ppi_ratio))))
    print(sim[-1], flush=True)
res['sim'] = sim; res['sim_seconds'] = time.time() - t1
r0 = [c for c in sim if c['rho'] == 0]
res['K1s'] = {'share_rho0_cells_gain_ge_0.02': float(np.mean([c['gain'] >= 0.02 for c in r0])), 'pass': bool(np.mean([c['gain'] >= 0.02 for c in r0]) >= 0.8)}
sw = [c for c in sim if c['kind'] == 'strong+weak']
res['K2s'] = {'pass': bool(all(c['ece_bds_cal'] < c['ece_judge0_raw'] for c in sw))}
res['K3s'] = {'mean_miscoverage': float(np.mean([c['miscoverage'] for c in sim])), 'pass': bool(0.08 <= np.mean([c['miscoverage'] for c in sim]) <= 0.12)}
res['K5s'] = {'min_cov': float(min(c['ppi_cov100'] for c in sw)), 'pass': bool(all(c['ppi_cov100'] >= 0.87 for c in sw))}
json.dump(res, open(os.path.join(OUT, 'summary.json'), 'w'), indent=1, default=float)
print(json.dumps({k: v for k, v in res.items() if k != 'sim'}, indent=1, default=float))
