"""J2 (NLI over BM25-retrieved spans), J3 (lexical/rule), J4 (hypothesis prior) for ContractNLI.
Writes ../feats/<split>[_shuf].json: per pair BM25 info, NLI s_E/s_C, gold."""
import json, os, re, sys, random, time
import numpy as np
from rank_bm25 import BM25Okapi
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data', 'contract-nli')
OUT = os.path.join(HERE, '..', 'feats'); os.makedirs(OUT, exist_ok=True)
tok = lambda s: re.findall(r'[a-z]+', s.lower())
NEG = re.compile(r"\b(not|no|nothing|neither|nor|without|except)\b|shall not|may not")
def spans_of(doc):
    return [doc['text'][a:b] for a, b in doc['spans']]
def run(split, shuffle=False, subsample=None):
    d = json.load(open(os.path.join(DATA, f'{split}.json'))); docs = d['documents']; L = d['labels']
    idx = list(range(len(docs)))
    if subsample: idx = sorted(random.Random(20261210).sample(idx, subsample))
    perm = list(range(len(docs)))
    if shuffle:
        rng = random.Random(7); rng.shuffle(perm); perm = [p if p != i else (i + 1) % len(docs) for i, p in enumerate(perm)]
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    import torch; torch.set_num_threads(8)
    name = os.environ.get('NLI_MODEL', 'cross-encoder/nli-deberta-v3-xsmall')  # deviation D1: base too slow on shared CPU
    tk = AutoTokenizer.from_pretrained(name); m = AutoModelForSequenceClassification.from_pretrained(name).eval()
    lab = {v.lower(): k for k, v in m.config.id2label.items()}
    rows = []; t0 = time.time()
    for i in idx:
        doc = docs[i]; src = docs[perm[i]]; sp = spans_of(src)
        bm = BM25Okapi([tok(s) or ['_'] for s in sp], k1=1.2, b=0.75)
        prem, meta = [], []
        for hid, h in L.items():
            q = tok(h['hypothesis']); sc = bm.get_scores(q); top = list(np.argsort(-sc)[:3])
            ann = doc['annotation_sets'][0]['annotations'][hid]
            meta.append(dict(doc=doc['id'], hid=hid, gold=ann['choice'], top=[int(t) for t in top],
                             bm25=float(sc[top[0]]) / max(len(q), 1),
                             negpar=int(bool(NEG.search(sp[top[0]].lower()))) ^ int(bool(NEG.search(h['hypothesis'].lower()))),
                             rec3=(None if shuffle or not ann['spans'] else int(any(t in ann['spans'] for t in top)))))
            prem += [(sp[t][:2000], h['hypothesis']) for t in top]
        with torch.no_grad():
            order = np.argsort([len(p) for p, _ in prem]); P = np.zeros((len(prem), 3))
            for b in range(0, len(prem), 32):
                ix = order[b:b+32]
                enc = tk([prem[k][0] for k in ix], [prem[k][1] for k in ix], truncation='only_first', max_length=192, padding=True, return_tensors='pt')
                P[ix] = torch.softmax(m(**enc).logits, -1).numpy()
        for k, r in enumerate(meta):
            pp = P[3*k:3*k+3]; r['sE'] = float(pp[:, lab['entailment']].max()); r['sC'] = float(pp[:, lab['contradiction']].max())
        rows += meta
        if len(rows) % 170 == 0: print(split, len(rows), round(time.time() - t0), flush=True)
    json.dump(dict(rows=rows, seconds=time.time() - t0, model=name), open(os.path.join(OUT, f'{split}{"_shuf" if shuffle else ""}.json'), 'w'))
    print(split, shuffle, len(rows), time.time() - t0, flush=True)
if __name__ == '__main__':
    run('dev'); run('test'); run('train', subsample=60); run('test', shuffle=True)
