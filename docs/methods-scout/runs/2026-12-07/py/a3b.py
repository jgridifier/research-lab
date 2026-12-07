import pandas as pd, numpy as np, json, warnings
from statsmodels.tsa.statespace.sarimax import SARIMAX
import statsmodels.api as sm
warnings.filterwarnings('ignore')
p=pd.read_csv('out/panel.csv').set_index('month'); S=p.filter(like='s_').values
def bc(a,b): return np.abs(a-b).sum()/(a+b).sum()
y=pd.Series([np.nan]*12+[bc(S[t],S[t-12]) for t in range(12,len(p))],index=p.index)
X=pd.DataFrame({v:(p[v]-p[v].shift(12)).abs() for v in ['pb','rr','fails','rate']})
D=pd.DataFrame({'y':y}).join(X).dropna()
g=pd.read_csv('out/a3b_gdm.csv').set_index('month')
test=[m for m in D.index if m>='2022-01']; pred={k:[] for k in ['naive','ols','ardl','sarimax']}
for m in test:
    tr=D.loc[:m].iloc[:-1]; xt=D.loc[[m]]
    pred['naive'].append(tr.y.iloc[-1])
    o=sm.OLS(tr.y,sm.add_constant(tr[X.columns])).fit(); pred['ols'].append(float(o.predict(sm.add_constant(xt[X.columns],has_constant='add')).iloc[0]))
    A=D.loc[:m].copy(); A['ylag']=A.y.shift(1)
    for v in X.columns: A[v+'_l1']=A[v].shift(1)
    A=A.dropna(); cols=['ylag']+list(X.columns)+[v+'_l1' for v in X.columns]
    a=sm.OLS(A.y.iloc[:-1],sm.add_constant(A[cols].iloc[:-1])).fit(); pred['ardl'].append(float(a.predict(sm.add_constant(A[cols],has_constant='add').iloc[[-1]]).iloc[0]))
    try:
        s=SARIMAX(tr.y.values,exog=tr[X.columns].values,order=(1,0,0),trend='c').fit(disp=False)
        pred['sarimax'].append(float(s.forecast(1,exog=xt[X.columns].values)[0]))
    except Exception: pred['sarimax'].append(np.nan)
P=pd.DataFrame(pred,index=test); P['y']=D.loc[test,'y']; P['gdm']=g.loc[test,'gdm']
assert np.allclose(P.y,g.loc[test,'y'],atol=1e-9)
trmean=[D.loc[:m].iloc[:-1].y.mean() for m in test]; P['gdm_fb']=P.gdm.fillna(pd.Series(trmean,index=test))
rm=lambda c,idx: float(np.sqrt(((P.loc[idx,c]-P.loc[idx,'y'])**2).mean()))
ok=P.index[P.gdm.notna()]; allx=P.index
res={'n_test':len(P),'gdm_failed_fits':int(P.gdm.isna().sum()),'failed_months':list(P.index[P.gdm.isna()]),
 'rmse_common':{c:rm(c,ok) for c in ['naive','ols','ardl','sarimax','gdm']},'n_common':len(ok),
 'rmse_all48':{**{c:rm(c,allx) for c in ['naive','ols','ardl','sarimax']},'gdm_fallback_trainmean':rm('gdm_fb',allx)},
 'sarimax_fail':int(P.sarimax.isna().sum())}
best=min(res['rmse_common'][c] for c in ['ols','ardl','sarimax'])
res['ratio_gdm_to_best_std_common']=res['rmse_common']['gdm']/best
res['promising']=res['ratio_gdm_to_best_std_common']<=0.90
P.to_csv('out/a3b_all.csv'); json.dump(res,open('out/a3b.json','w'),indent=1); print(json.dumps(res,indent=1))
