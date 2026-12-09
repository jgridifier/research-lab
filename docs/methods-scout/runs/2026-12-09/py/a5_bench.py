import numpy as np, pandas as pd, json, warnings
warnings.filterwarnings('ignore')
from statsmodels.tsa.statespace.sarimax import SARIMAX
res={}
for book in ['Corning_mock','MorganStanley_mock']:
    Y=pd.read_csv(f'out/{book}/Y.csv',index_col=0); T=pd.read_csv(f'out/{book}/traits.csv',index_col=0)
    yrs=Y.index.values; TT=yrs[-1]
    S=Y.div(Y.sum(1),axis=0); LS=np.log(S.where(S>0))
    ch=LS.diff()  # log share change
    tgt=ch.loc[TT]; prev=LS.loc[TT-1]
    ok=tgt.notna()&ch.loc[TT-1].notna()
    Td=pd.get_dummies(T.drop(columns=[c for c in T.columns if c.startswith('X')]),drop_first=True).astype(float)
    F=np.c_[np.ones(len(T)),Td.values,T[[f'X{j}' for j in range(1,11)]].values]; F=pd.DataFrame(F,index=T.index)
    preds={}
    preds['no_change']=pd.Series(0.0,index=Y.columns)
    # pooled OLS cross-section: last observed change on features
    yl=ch.loc[TT-1]; m=yl.notna()
    b=np.linalg.lstsq(F[m].values,yl[m].values,rcond=None)[0]; preds['pooled_ols']=pd.Series(F.values@b,index=Y.columns)
    # pooled ARDL(1): y_t = a + phi y_{t-1} + feat, stacked over t<=TT-1
    rows=[];ys=[]
    for t in yrs[2:-1]:
        mm=ch.loc[t].notna()&ch.loc[t-1].notna()
        rows.append(np.c_[ch.loc[t-1][mm].values,F[mm].values]); ys.append(ch.loc[t][mm].values)
    Xa=np.vstack(rows); ya=np.concatenate(ys); ba=np.linalg.lstsq(Xa,ya,rcond=None)[0]
    preds['pooled_ardl1']=pd.Series(np.c_[ch.loc[TT-1].fillna(0).values,F.values]@ba,index=Y.columns)
    # per-program SARIMAX(1,0,0)+const on log share up to TT-1
    sp={}
    for pid in Y.columns[ok.values]:
        s=LS.loc[:TT-1,pid].dropna()
        if len(s)<4: sp[pid]=0.0; continue
        try:
            r=SARIMAX(s.values,order=(1,0,0),trend='c').fit(disp=False,maxiter=200)
            sp[pid]=float(r.forecast(1)[0]-s.values[-1])
        except Exception: sp[pid]=0.0
    preds['sarimax_100c']=pd.Series(sp)
    d=pd.read_csv(f'out/{book}/a5_dcca_pred.csv',index_col=0)
    preds['dcca_rank1']=np.log(d.pred_T.clip(lower=1e-9)/d.pred_prev.clip(lower=1e-9))
    w=S.loc[TT-1][ok]; w=w/w.sum()
    out={'n':int(ok.sum()),'target_sd':float(tgt[ok].std())}
    for k,p in preds.items():
        e=(tgt[ok]-p.reindex(tgt[ok].index).fillna(0.0))
        out[k]={'rmse':float(np.sqrt((e**2).mean())),'wrmse':float(np.sqrt((w*e**2).sum()))}
    # paired block bootstrap (program resample) for dcca - ardl MSE
    rng=np.random.default_rng(20261209); idx=tgt[ok].index
    e1=(tgt[idx]-preds['dcca_rank1'].reindex(idx).fillna(0))**2; e2=(tgt[idx]-preds['pooled_ardl1'].reindex(idx))**2
    dd=(e1-e2).values; bs=[dd[rng.integers(0,len(dd),len(dd))].mean() for _ in range(2000)]
    out['dcca_minus_ardl_mse']=float(dd.mean()); out['ci90']=[float(np.percentile(bs,5)),float(np.percentile(bs,95))]
    res[book]=out; print(book,json.dumps(out,indent=1))
json.dump(res,open('out/a5_summary.json','w'),indent=1)
