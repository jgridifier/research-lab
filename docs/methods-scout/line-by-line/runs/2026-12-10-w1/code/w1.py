"""W1: calc-linkbase data reconciliation + gross-error detection on SEC FS&N.
Implements PREREG.md. Reads data/<month>/{cal,num}.tsv. Seed 20261210."""
import sys, time, json, math
import numpy as np, pandas as pd
from collections import defaultdict
from scipy import stats
from sklearn.ensemble import IsolationForest

DATA = sys.argv[1] if len(sys.argv) > 1 else '/workspace/line-by-line/data'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/workspace/line-by-line/runs/2026-12-10-w1/outputs'
TRAIN, TEST = ['2026_08', '2026_09'], '2026_10'
SEED = 20261210
rng = np.random.default_rng(SEED)

def load(month):
    cal = pd.read_csv(f'{DATA}/{month}/cal.tsv', sep='\t', dtype=str)
    cal['w'] = cal.negative.astype(float)          # 'negative' column holds the +/-1 weight
    num = pd.read_csv(f'{DATA}/{month}/num.tsv', sep='\t', low_memory=False,
                      usecols=['adsh', 'tag', 'ddate', 'qtrs', 'uom', 'dimh', 'iprx', 'value', 'coreg', 'dcml'],
                      dtype={'value': float, 'ddate': str, 'qtrs': str})
    num = num[(num.dimh == '0x00000000') & (num.iprx == 0) & (num.uom == 'USD') & num.coreg.isna() & num.value.notna()]
    num = num.drop_duplicates(['adsh', 'tag', 'ddate', 'qtrs'])
    num['dcml'] = pd.to_numeric(num.dcml, errors='coerce').fillna(0).clip(-9, 4)
    return cal, num

def build_units(cal, num):
    """Return list of filing-context units: dict(adsh, ctx, tags[list], y[np], h[np], eqs[list of (idx array, weight array)])."""
    facts = defaultdict(dict)
    for a, t, d, q, v, dc in zip(num.adsh, num.tag, num.ddate, num.qtrs, num.value, num.dcml):
        facts[(a, d, q)][t] = (v, dc)
    rel = defaultdict(list)
    for a, g, p, c, w in zip(cal.adsh, cal.grp, cal.ptag, cal.ctag, cal.w):
        rel[(a, g, p)].append((c, w))
    by_adsh = defaultdict(list)
    for (a, g, p), ch in rel.items():
        by_adsh[a].append((p, tuple(sorted(ch))))
    ctx_by_adsh = defaultdict(list)
    for k in facts: ctx_by_adsh[k[0]].append(k)
    units = []
    for a, eqdefs in by_adsh.items():
        eqdefs = list(set(eqdefs))
        for key in ctx_by_adsh.get(a, []):
            f = facts[key]; tagidx = {}; eqs = []
            for p, ch in eqdefs:
                if p not in f or any(c not in f for c, _ in ch) or any(c == p for c, _ in ch):
                    continue
                ids = []
                for t in (p,) + tuple(c for c, _ in ch):
                    if t not in tagidx: tagidx[t] = len(tagidx)
                    ids.append(tagidx[t])
                wts = np.array([1.0] + [-w for _, w in ch])
                eqs.append((np.array(ids), wts))
            if not eqs: continue
            tags = list(tagidx)
            y = np.array([f[t][0] for t in tags]); dc = np.array([f[t][1] for t in tags])
            units.append(dict(adsh=a, ctx=key[1:], tags=tags, y=y, h=0.5 * 10.0 ** (-dc), eqs=eqs,
                              parent=np.array([any(e[0][0] == i for e in eqs) for i in range(len(tags))]),
                              child=np.array([any(i in e[0][1:] for e in eqs) for i in range(len(tags))])))
    return units

def Amat(u, eqs=None):
    eqs = eqs if eqs is not None else u['eqs']
    A = np.zeros((len(eqs), len(u['tags'])))
    for r, (ids, w) in enumerate(eqs):
        np.add.at(A[r], ids, w)
    return A

def residuals(u, y=None):
    y = u['y'] if y is None else y
    return np.array([w @ y[ids] for ids, w in u['eqs']])

def balanced(u, y=None):
    y = u['y'] if y is None else y
    r = residuals(u, y)
    par = np.array([abs(y[ids[0]]) for ids, _ in u['eqs']])
    return np.all(np.abs(r) <= np.maximum(1.0, 1e-4 * par)), r

def reconcile(u, y, s, A=None):
    """WLS reconciliation; returns gamma, dof, z (per line)."""
    A = Amat(u) if A is None else A
    sig2 = (s * u['h']) ** 2 / 3.0
    r = A @ y
    V = (A * sig2) @ A.T
    Vp = np.linalg.pinv(V, rcond=1e-10, hermitian=True)
    gamma = float(r @ Vp @ r); dof = int(np.linalg.matrix_rank(V))
    e = sig2 * (A.T @ (Vp @ r))
    vare = np.einsum('ij,jk,ki->i', (A * sig2).T, Vp, A * sig2)
    z = np.where(vare > 0, np.abs(e) / np.sqrt(np.maximum(vare, 1e-300)), 0.0)
    return gamma, dof, z

def pick(z, rng):
    m = z.max()
    if m <= 0: return int(rng.integers(len(z))), True
    top = np.flatnonzero(z >= m * (1 - 1e-9))
    return int(rng.choice(top)), len(top) > 1

def plant(u, kind, rng):
    y = u['y'].copy(); n = len(y)
    if kind == 'dropped_child':
        cand = np.flatnonzero(u['child'] & (y != 0))
    else:
        cand = np.flatnonzero(y != 0)
    if len(cand) == 0: return None
    j = int(rng.choice(cand))
    if kind == 'sign_flip': y[j] = -y[j]
    elif kind == 'scale_x1000': y[j] = y[j] * 1000
    elif kind == 'dropped_child': y[j] = 0.0
    elif kind == 'transposition':
        unit = 2 * u['h'][j]; q = int(round(abs(y[j]) / unit)); s = str(q)
        pairs = [i for i in range(len(s) - 1) if s[i] != s[i + 1]]
        if not pairs: return None
        i = int(rng.choice(pairs)); s2 = s[:i] + s[i + 1] + s[i] + s[i + 2:]
        y[j] = math.copysign(int(s2) * unit, y[j])
    return y, j

def scramble(u, rng):
    """N2: child tags permuted at random within the filing-context; equation sizes and parents kept."""
    n = len(u['tags']); eqs = []
    for ids, w in u['eqs']:
        pool = np.setdiff1d(np.arange(n), [ids[0]])
        k = len(ids) - 1
        if len(pool) < k: eqs.append((ids, w)); continue
        eqs.append((np.concatenate([[ids[0]], rng.choice(pool, k, replace=False)]), w))
    return eqs

BENF = np.log10(1 + 1 / np.arange(1, 10))
def first_digit(v):
    v = np.abs(v[v != 0]); return (v / 10 ** np.floor(np.log10(v))).astype(int).clip(1, 9)

def main():
    t0 = time.time(); log = {}
    # ---------------- train: noise scales + calibration ----------------
    train_units = []
    for m in TRAIN:
        cal, num = load(m); train_units += build_units(cal, num)
    zs = defaultdict(list); tagvals = defaultdict(list)
    for u in train_units:
        sig2 = u['h'] ** 2 / 3
        for ids, w in u['eqs']:
            zr = abs(w @ u['y'][ids]) / math.sqrt(max((w ** 2 * sig2[ids]).sum(), 1e-300))
            for i in ids: zs[u['tags'][i]].append(zr)
        for t, v in zip(u['tags'], u['y']): tagvals[t].append(abs(v))
    s_tag = {t: max(1.0, float(np.median(v)) / 0.6745) for t, v in zs.items()}
    med = {t: float(np.median(v)) for t, v in tagvals.items()}
    S = lambda u: np.array([s_tag.get(t, 1.0) for t in u['tags']])
    calib = []
    for u in train_units:
        ok, _ = balanced(u)
        if ok:
            _, _, z = reconcile(u, u['y'], S(u)); calib.append(z.max())
    calib = np.sort(np.array(calib))
    def pval(score):
        return (1 + len(calib) - np.searchsorted(calib, score, side='left')) / (len(calib) + 1)
    log['train_units'] = len(train_units); log['calib_n'] = len(calib)
    # IsolationForest baseline trained on training lines
    def feats(u, y):
        lr = np.array([math.log10(abs(v) + 1) - math.log10(med.get(t, abs(v)) + 1) if t in med else 0.0 for t, v in zip(u['tags'], y)])
        neq = np.array([sum(i in ids for ids, _ in u['eqs']) for i in range(len(y))])
        return np.column_stack([np.log10(np.abs(y) + 1), np.sign(y), lr, u['parent'].astype(float), neq])
    Xtr = np.vstack([feats(u, u['y']) for u in train_units])
    sub = rng.choice(len(Xtr), min(200000, len(Xtr)), replace=False)
    iso = IsolationForest(n_estimators=200, random_state=SEED).fit(Xtr[sub])
    log['train_seconds'] = round(time.time() - t0, 1)
    # ---------------- test ----------------
    cal, num = load(TEST); units = build_units(cal, num)
    clean = [u for u in units if balanced(u)[0]]
    broken = [u for u in units if not balanced(u)[0]]
    log.update(test_units=len(units), test_clean=len(clean), test_broken=len(broken))
    # C7 timing: reconcile + tests on the whole October month
    t1 = time.time()
    for u in units: reconcile(u, u['y'], S(u))
    log['C7_seconds_full_month'] = round(time.time() - t1, 2)
    # Benford per filing (all USD no-dim facts)
    fil_digits = {a: np.bincount(first_digit(g.value.values), minlength=10)[1:] for a, g in num.groupby('adsh')}
    def benford_p(counts):
        n = counts.sum()
        if n < 10: return 1.0
        return float(stats.chisquare(counts, n * BENF).pvalue)
    # ---- N1 & N3
    n1 = np.array([pval(reconcile(u, u['y'], S(u))[2].max()) for u in clean])
    n3 = []
    for u in clean:
        y = u['y'] + rng.uniform(-1, 1, len(u['y'])) * u['h']
        n3.append(pval(reconcile(u, y, S(u))[2].max()))
    def bh(p, q=0.05):
        p = np.asarray(p); n = len(p); o = np.argsort(p); thr = q * np.arange(1, n + 1) / n
        k = np.flatnonzero(p[o] <= thr); flag = np.zeros(n, bool)
        if len(k): flag[o[:k.max() + 1]] = True
        return flag
    rows = []
    kinds = ['transposition', 'sign_flip', 'scale_x1000', 'dropped_child']
    for kind in kinds:
        for ui, u in enumerate(clean):
            pl = plant(u, kind, rng)
            if pl is None: continue
            y, j = pl
            s = S(u)
            g, dof, z = reconcile(u, y, s); jh, tie = pick(z, rng)
            # identifiability: corrupted line only in single-child... measured by tie on true line
            ztrue_tied = tie and z[j] >= z.max() * (1 - 1e-9)
            # B0
            r = residuals(u, y); par = np.array([abs(y[ids[0]]) for ids, _ in u['eqs']])
            viol = np.abs(r) > np.maximum(1.0, 1e-4 * par)
            vl = np.unique(np.concatenate([u['eqs'][k][0] for k in np.flatnonzero(viol)])) if viol.any() else np.arange(len(y))
            b0 = int(rng.choice(vl)); b0_exp = float(j in vl) / len(vl)
            # B1
            k = int(np.argmax(np.abs(r))); ids = u['eqs'][k][0]; b1 = int(ids[np.argmax(np.abs(y[ids]))])
            # B2
            b2 = int(np.argmin(iso.score_samples(feats(u, y))))
            # N2 scrambled links
            eqs2 = scramble(u, rng); A2 = Amat(u, eqs2)
            _, _, z2 = reconcile(u, y, s, A2); jn2, _ = pick(z2, rng)
            # B3 Benford on the filing with this one value changed
            cnt = fil_digits.get(u['adsh'], np.zeros(9)).copy()
            d0 = first_digit(u['y'][[j]]); d1 = first_digit(y[[j]])
            if len(d0): cnt[d0[0] - 1] -= 1
            if len(d1): cnt[d1[0] - 1] += 1
            rows.append(dict(kind=kind, unit=ui, n_lines=len(y), n_eqs=len(u['eqs']), dof=dof,
                             p=pval(z.max()), hit=int(jh == j), tie=int(tie), true_in_tie=int(ztrue_tied),
                             b0=int(b0 == j), b0_exp=b0_exp, b1=int(b1 == j), b2=int(b2 == j), n2=int(jn2 == j),
                             n2_exp_b0=b0_exp, benford_p=benford_p(cnt)))
    df = pd.DataFrame(rows)
    df['flag'] = bh(df.p.values)
    df.to_csv(f'{OUT}/planted_results.csv', index=False)
    benf_clean = np.array([benford_p(fil_digits.get(u['adsh'], np.zeros(9))) for u in clean])
    # broken October descriptive
    bro = []
    for u in broken:
        g, dof, z = reconcile(u, u['y'], S(u)); bro.append(dict(adsh=u['adsh'], n_lines=len(u['y']), gamma=g, dof=dof, p=pval(z.max()),
                                                           top_tag=u['tags'][int(np.argmax(z))]))
    bro = pd.DataFrame(bro); bro['flag'] = bh(bro.p.values) if len(bro) else []
    bro.to_csv(f'{OUT}/october_broken_flags.csv', index=False)
    # summary
    by = df.groupby('kind')[['hit', 'b0', 'b0_exp', 'b1', 'b2', 'n2', 'flag', 'tie', 'true_in_tie']].mean().round(4)
    ident = df[df.true_in_tie == 0].groupby('kind').hit.mean().round(4)
    acc = by.hit.mean(); b1 = by.b1.mean(); b0 = by.b0_exp.mean(); n2 = by.n2.mean()
    summ = dict(log, per_kind=by.to_dict(orient='index'), acc_identifiable_by_kind=ident.to_dict(),
                n_planted=len(df), n_by_kind=df.kind.value_counts().to_dict(),
                C1_acc=round(acc, 4), C1_pass=bool(acc >= 0.80),
                C2_b1=round(b1, 4), C2_pass=bool(acc >= b1 + 0.25),
                C3_pass=bool(all(by.hit > by.b2)), C3_detail={k: (by.hit[k], by.b2[k]) for k in by.index},
                C4_N1_flag_rate=round(float(bh(n1).mean()), 4), C4_pass=bool(bh(n1).mean() <= 0.05),
                C5_N2_acc=round(n2, 4), C5_B0_acc=round(b0, 4), C5_pass=bool(abs(n2 - b0) <= 0.05),
                C6_N3_flag_rate=round(float(bh(np.array(n3)).mean()), 4), C6_pass=bool(bh(np.array(n3)).mean() <= 0.05),
                C7_pass=bool(log['C7_seconds_full_month'] < 60),
                planted_detection_rate_BH=round(float(df.flag.mean()), 4),
                B3_benford_flag_rate_planted=round(float((df.benford_p < 0.05).mean()), 4),
                B3_benford_flag_rate_clean=round(float((benf_clean < 0.05).mean()), 4),
                share_true_line_tied=round(float(df.true_in_tie.mean()), 4),
                october_broken_units=len(bro), october_broken_flagged_BH=int(bro.flag.sum()) if len(bro) else 0,
                total_seconds=round(time.time() - t0, 1))
    json.dump(summ, open(f'{OUT}/summary.json', 'w'), indent=1, default=float)
    print(json.dumps(summ, indent=1, default=float))

if __name__ == '__main__':
    main()
