"""SYNTHETIC Q2 mocks -> per-program numeric features (no text, no labels). Answer key loaded separately for scoring."""
import json, numpy as np, pandas as pd
BASE='/workspace/q2-mock-zbb/output'
MOCKS=['Corning_mock','MorganStanley_mock']
FEATS=['contractor_share','log_usd_per_fte','vol','slope3','gap_sd','log_size']
def features(h, maxyear=None):
    if maxyear is not None: h=h[h.fiscal_year<=maxyear]
    out={}
    for pid,g in h.sort_values('fiscal_year').groupby('program_id'):
        if len(g)<4: continue
        la=np.log(g.actual_usd.values); lb=np.log(g.budget_usd.values); yr=g.fiscal_year.values
        fte=g.headcount_fte.values; con=g.contractor_fte.values
        tot=fte+con
        cs=float(np.mean(np.where(tot>0,con/np.where(tot>0,tot,1),0)))
        upf=float(np.log(g.actual_usd.mean()/max(fte.mean(),0.1)))
        vol=float(np.std(np.diff(la),ddof=1))
        s3=float(np.polyfit(yr[-3:],la[-3:],1)[0])
        gap=float(np.std(la-lb,ddof=1))
        out[pid]=[cs,upf,vol,s3,gap,float(la.mean())]
    return pd.DataFrame.from_dict(out,orient='index',columns=FEATS)
def load(mock, maxyear=None):
    p=pd.read_csv(f'{BASE}/{mock}/programs.csv').set_index('program_id')
    h=pd.read_csv(f'{BASE}/{mock}/history.csv')
    F=features(h,maxyear)
    g=json.load(open(f'{BASE}/{mock}/ground_truth.json'))
    mis={m['program_id']:m['mismatch_type'] for m in g['mismatch_text_vs_numbers']}
    drift={d['program_id']:d for d in g['category_drift']}
    lab=p.loc[F.index,['stated_cost_type','stated_discretionary','stated_intent']]
    return F,lab,mis,drift,h
