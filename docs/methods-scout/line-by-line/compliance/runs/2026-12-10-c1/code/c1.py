"""C1: ATT&CK technique -> NIST 800-53 r5 'mitigates' link recovery. Implements PREREG.md.
Usage: python c1.py <data_dir> <out_dir>"""
import sys, re, json, time, collections
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.isotonic import IsotonicRegression
from scipy.optimize import linear_sum_assignment

DATA = sys.argv[1] if len(sys.argv) > 1 else '../../../data'
OUT = sys.argv[2] if len(sys.argv) > 2 else '../outputs'
ALPHA = 0.20

def norm_id(cid):
    f, n = cid.upper().split('-'); return f'{f}-{int(n):02d}'

def load():
    m = json.load(open(f'{DATA}/map_16_1.json'))['mapping_objects']
    links = collections.defaultdict(set); nonmap = set()
    for x in m:
        if x['status'] == 'complete' and x['mapping_type'] == 'mitigates': links[x['attack_object_id']].add(x['capability_id'])
        elif x['status'] == 'non_mappable': nonmap.add(x['attack_object_id'])
    stix = json.load(open(f'{DATA}/ent16.json'))['objects']; ttext = {}
    for o in stix:
        if o.get('type') != 'attack-pattern' or o.get('revoked') or o.get('x_mitre_deprecated'): continue
        eid = next((r['external_id'] for r in o.get('external_references', []) if r.get('source_name') == 'mitre-attack'), None)
        if eid: ttext[eid] = o['name'] + '. ' + re.sub(r'\(Citation:[^)]*\)', '', o.get('description', ''))
    cat = json.load(open(f'{DATA}/oscal_53r5.json'))['catalog']; ctext = {}
    def prose(parts):
        out = []
        for p in parts or []:
            if p.get('name') in ('statement', 'guidance', 'item'): out.append(p.get('prose', ''))
            if p.get('name') in ('statement', 'guidance', 'item'): out += prose(p.get('parts'))
        return out
    for g in cat['groups']:
        for c in g.get('controls', []):
            ctext[norm_id(c['id'])] = c['title'] + '. ' + ' '.join(prose(c.get('parts')))
    controls = sorted({c for s in links.values() for c in s})
    missing = [c for c in controls if c not in ctext]
    techs = sorted(t for t in links if t in ttext)
    nm = sorted(t for t in nonmap if t in ttext and t not in links)
    return links, ttext, ctext, controls, techs, nm, missing

def sinkhorn_unbalanced(C, a, b, eps, tau, iters=500):
    K = np.exp(-C / eps); u = np.ones(len(a)); v = np.ones(len(b)); fi = tau / (tau + eps)
    for _ in range(iters):
        u = (a / np.maximum(K @ v, 1e-300)) ** fi
        v = (b / np.maximum(K.T @ u, 1e-300)) ** fi
    return u[:, None] * K * v[None, :]

def ot_scores(S, prior, kbar, eps, tau):
    n = S.shape[0]; a = np.full(n, kbar); b = prior / prior.sum() * kbar * n
    T = sinkhorn_unbalanced(1 - S, a, b, eps, tau); return T / kbar

def Ymat(tlist, links, controls):
    ci = {c: j for j, c in enumerate(controls)}; Y = np.zeros((len(tlist), len(controls)), bool)
    for i, t in enumerate(tlist):
        for c in links[t]: Y[i, ci[c]] = True
    return Y

def crc_threshold(P, Y, alpha):
    """largest lambda with (n/(n+1)) mean FNR(lambda) + 1/(n+1) <= alpha (FNR loss bounded by 1)."""
    n = len(P); cands = np.unique(P)[::-1]
    pos = Y.sum(1)
    for lam in cands:
        fnr = 1 - ((P >= lam) & Y).sum(1) / pos
        if n / (n + 1) * fnr.mean() + 1 / (n + 1) <= alpha: return lam
    return cands[-1]

def set_eval(P, Y, lam):
    sel = P >= lam; fnr = 1 - (sel & Y).sum(1) / Y.sum(1); return float(fnr.mean()), float(sel.sum(1).mean())

def recall_at(P, Y, k=10):
    top = np.argsort(-P, 1)[:, :k]; hit = np.take_along_axis(Y, top, 1).sum(); return float(hit / Y.sum())

def bm25(Q, D, k1=1.2, b=0.75):
    cv = CountVectorizer(stop_words='english'); cv.fit(list(D) + list(Q))
    Dm = cv.transform(D).toarray().astype(float); Qm = (cv.transform(Q).toarray() > 0).astype(float)
    N = len(D); df = (Dm > 0).sum(0); idf = np.log((N - df + 0.5) / (df + 0.5) + 1)
    dl = Dm.sum(1, keepdims=True); tf = Dm * (k1 + 1) / (Dm + k1 * (1 - b + b * dl / dl.mean()))
    return Qm @ (tf * idf).T

def run_seed(seed, links, ttext, ctext, controls, techs, nm):
    rng = np.random.default_rng(20261210 + seed)
    parents = sorted({t.split('.')[0] for t in techs}); rng.shuffle(parents)
    fitp = set(parents[: len(parents) // 2]); fp = sorted(fitp); rng.shuffle(fp); trp = set(fp[: len(fp) // 2])
    test = [t for t in techs if t.split('.')[0] not in fitp]
    train = [t for t in techs if t.split('.')[0] in trp]
    cal = [t for t in techs if t.split('.')[0] in fitp and t.split('.')[0] not in trp]
    vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, stop_words='english', min_df=2)
    vec.fit([ctext[c] for c in controls] + [ttext[t] for t in train + cal])
    Cm = vec.transform([ctext[c] for c in controls])
    sim = lambda ts: (vec.transform([ttext[t] for t in ts]) @ Cm.T).toarray()
    Ytr, Yca, Yte = Ymat(train, links, controls), Ymat(cal, links, controls), Ymat(test, links, controls)
    prior = Ytr.sum(0) + 1.0; kbar = Ytr.sum(1).mean()
    Str, Sca, Ste = sim(train), sim(cal), sim(test)
    best = max(((e, t) for e in (0.02, 0.05, 0.1) for t in (0.1, 1, 10)),
               key=lambda et: average_precision_score(Ytr.ravel(), ot_scores(Str, prior, kbar, *et).ravel()))
    Pca, Pte = ot_scores(Sca, prior, kbar, *best), ot_scores(Ste, prior, kbar, *best)
    iso = IsotonicRegression(out_of_bounds='clip').fit(Pca.ravel(), Yca.ravel())
    Pca_c, Pte_c = iso.predict(Pca.ravel()).reshape(Pca.shape), iso.predict(Pte.ravel()).reshape(Pte.shape)
    # tie-break isotonic plateaus with the raw OT score (monotone, keeps calibration levels)
    Pca_c = Pca_c + 1e-9 * Pca / Pca.max(); Pte_c = Pte_c + 1e-9 * Pte / Pte.max()
    r = {'seed': seed, 'n_train': len(train), 'n_cal': len(cal), 'n_test': len(test), 'eps_tau': best,
         'base_rate': float(Yte.mean())}
    r['M_auprc'] = average_precision_score(Yte.ravel(), Pte_c.ravel())
    r['B1_auprc'] = average_precision_score(Yte.ravel(), Ste.ravel())
    B3te = np.tile(prior, (len(test), 1)) + 1e-6 * Ste   # tiny text tie-break so B3 is not degenerate
    r['B3_auprc'] = average_precision_score(Yte.ravel(), np.tile(prior, (len(test), 1)).ravel())
    r['B4_auprc'] = average_precision_score(Yte.ravel(), (Ste * prior).ravel())
    r['M_r10'], r['B1_r10'], r['B3_r10'], r['B4_r10'] = recall_at(Pte_c, Yte), recall_at(Ste, Yte), recall_at(B3te, Yte), recall_at(Ste * prior, Yte)
    lamM = crc_threshold(Pca_c, Yca, ALPHA); r['M_fnr'], r['M_size'] = set_eval(Pte_c, Yte, lamM)
    lamB = crc_threshold(Sca, Yca, ALPHA); r['B1_fnr'], r['B1_size'] = set_eval(Ste, Yte, lamB)
    # B2 BM25 + Hungarian (one-to-one)
    Bm = bm25([ttext[t] for t in test], [ctext[c] for c in controls]); ri, cj = linear_sum_assignment(-Bm)
    tp = Yte[ri, cj].sum(); prec = tp / len(ri); rec = tp / Yte.sum(); r['B2_f1'] = float(2 * prec * rec / max(prec + rec, 1e-12))
    selM = Pte_c >= lamM; tpM = (selM & Yte).sum(); pM = tpM / max(selM.sum(), 1); rM = tpM / Yte.sum(); r['M_f1'] = float(2 * pM * rM / max(pM + rM, 1e-12))
    # N1 shuffled labels
    perm = rng.permutation(len(test)); Yn = Yte[perm]
    r['N1_M_auprc'] = average_precision_score(Yn.ravel(), Pte_c.ravel())
    r['N1_B3_auprc'] = average_precision_score(Yn.ravel(), np.tile(prior, (len(test), 1)).ravel())
    # N2 shuffled text
    Sn = Ste[rng.permutation(len(test))]; Pn = ot_scores(Sn, prior, kbar, *best)
    r['N2_M_auprc'] = average_precision_score(Yte.ravel(), Pn.ravel())
    r['N2_gain_over_B3'] = r['N2_M_auprc'] - r['B3_auprc']
    # E1 gap detection: non-mappable techniques scored together with test techniques
    if nm:
        Sall = np.vstack([Ste, sim(nm)]); Pall = ot_scores(Sall, prior, kbar, *best)
        Pall_c = iso.predict(Pall.ravel()).reshape(Pall.shape)
        mx = Pall_c.max(1); calmx = np.sort(Pca_c.max(1))
        p = (1 + np.searchsorted(calmx, mx, side='right')) / (len(calmx) + 1)  # small max-score => small p (gap)
        lab = np.r_[np.zeros(len(test)), np.ones(len(nm))]
        r['E1_auroc'] = float(roc_auc_score(lab, -mx))
        o = np.argsort(p); m_ = len(p); k = np.flatnonzero(p[o] <= 0.1 * np.arange(1, m_ + 1) / m_)
        flag = np.zeros(m_, bool)
        if len(k): flag[o[:k.max() + 1]] = True
        r['E1_flag_nonmap'] = float(flag[lab == 1].mean()); r['E1_flag_mappable'] = float(flag[lab == 0].mean())
    return {k: (float(v) if isinstance(v, (np.floating, float)) else v) for k, v in r.items()}

def main():
    t0 = time.time(); links, ttext, ctext, controls, techs, nm, missing = load()
    info = dict(n_links=sum(len(links[t]) for t in techs), n_techniques=len(techs), n_controls=len(controls),
                n_nonmappable=len(nm), controls_missing_text=missing)
    res = [run_seed(s, links, ttext, ctext, controls, techs, nm) for s in range(5)]
    mean = {k: float(np.mean([r[k] for r in res])) for k in res[0] if isinstance(res[0][k], float)}
    crit = dict(
        C1=(mean['M_auprc'], max(mean['B1_auprc'], mean['B3_auprc'], mean['B4_auprc']) + 0.02),
        C2=(mean['M_r10'], mean['B1_r10'] + 0.05),
        C3=(mean['M_fnr'], 0.22), C4=(mean['M_size'], 0.9 * mean['B1_size']),
        C5=(mean['N1_M_auprc'], mean['N1_B3_auprc'] + 0.02), C6=(mean['N2_gain_over_B3'], 0.01))
    passed = dict(C1=crit['C1'][0] >= crit['C1'][1], C2=crit['C2'][0] >= crit['C2'][1], C3=crit['C3'][0] <= 0.22,
                  C4=crit['C4'][0] <= crit['C4'][1], C5=crit['C5'][0] <= crit['C5'][1], C6=crit['C6'][0] <= 0.01)
    secs = time.time() - t0; passed['C7'] = secs < 120; crit['C7'] = (secs, 120)
    out = dict(info=info, mean=mean, criteria={k: dict(value=v[0], threshold=v[1], passed=bool(passed[k])) for k, v in crit.items()},
               per_seed=res, seconds=secs)
    json.dump(out, open(f'{OUT}/summary.json', 'w'), indent=1, default=str)
    print(json.dumps(dict(info=info, mean={k: round(v, 4) for k, v in mean.items()}, criteria=out['criteria']), indent=1, default=str))

if __name__ == '__main__':
    main()
