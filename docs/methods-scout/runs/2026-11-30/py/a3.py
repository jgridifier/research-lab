import sys,warnings,json,time; sys.path.insert(0,'py'); warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, statsmodels.api as sm
from statsmodels.tsa.statespace.sarimax import SARIMAX
from prep import load
d=load(); X=['dd_z','pt_z','ll_z']
nx=d[['id_rssd','year','dsh','pr','P','b2']].copy(); nx['year']-=1; nx.columns=['id_rssd','year','dsh_n','pr_n','P_n','b2_n']
D=d.merge(nx,on=['id_rssd','year'],how='inner')
# --- target 1: next-year dividend share (all firms with P_next>0 & lagged share defined)
T1=D[D.dsh_n.notna()&D.dsh.notna()].copy()
# zero pattern of next year: 1 = interior(both), 0 = boundary(all-dividend=1, all-buyback=0)
T1['cls']=np.where(T1.dsh_n>=1-1e-12,2,np.where(T1.dsh_n<=1e-12,0,1))  # 2 div-only,0 bb-only,1 both
print('T1 n',len(T1),T1.cls.value_counts().to_dict())
def ols_fit(tr,te,y,cols):
    m=sm.OLS(tr[y],sm.add_constant(tr[cols],has_constant='add')).fit(); return m.predict(sm.add_constant(te[cols],has_constant='add')).values
def coda_pred(tr,te,cols):
    # hurdle: P(dividend-only) by logit; interior (both channels) logit-share regression; back-transformed
    Xt=sm.add_constant(tr[cols],has_constant='add'); Xe=sm.add_constant(te[cols],has_constant='add')
    yb=(tr.cls==2).astype(float)
    try: p2=sm.Logit(yb,Xt).fit(disp=0,maxiter=200,method='bfgs').predict(Xe).values
    except Exception: p2=np.full(len(te),yb.mean())
    ii=tr[(tr.cls==1)]
    m=sm.OLS(np.log(ii.dsh_n/(1-ii.dsh_n)),sm.add_constant(ii[cols],has_constant='add')).fit(); z=m.predict(Xe).values; s2=m.scale
    sh=1/(1+np.exp(-z/np.sqrt(1+np.pi*s2/8)))
    return p2+(1-p2)*sh
rows=[]; models=['clim','persist','ols','ardl','sarimax','coda','coda_ardl']
for t in range(2016,2025):
    tr=T1[T1.year<t]; te=T1[T1.year==t]
    if len(te)<5: continue
    r=dict(y=te.dsh_n.values)
    r['clim']=np.full(len(te),tr.dsh_n.mean()); r['persist']=te.dsh.values
    r['ols']=ols_fit(tr,te,'dsh_n',X); r['ardl']=ols_fit(tr,te,'dsh_n',['dsh']+X)
    pr=r['ardl'].copy()
    for k,(i,row) in enumerate(te.iterrows()):
        h=D[(D.id_rssd==row.id_rssd)&(D.year<=t)&D.dsh.notna()].sort_values('year')
        if len(h)>=7:
            try:
                yv=h.dsh.values.astype(float); ex=h[X].values.astype(float)
                m=SARIMAX(yv[1:],exog=ex[:-1],order=(1,0,0),trend='c').fit(disp=False); pr[k]=m.get_forecast(1,exog=ex[-1:]).predicted_mean[0]
            except Exception: pass
    r['sarimax']=pr
    r['coda']=coda_pred(tr,te,X); r['coda_ardl']=coda_pred(tr,te,['dsh']+X)
    rows.append(r)
y=np.concatenate([r['y'] for r in rows]); rm=lambda m:float(np.sqrt(np.mean((np.concatenate([r[m] for r in rows])-y)**2)))
res1={m:rm(m) for m in models}; res1['n']=int(len(y)); print('dividend-share RMSE',res1)
# per-year win count coda_ardl vs ardl
res1['years_coda_ardl_beats_ardl']=int(sum(np.sqrt(np.mean((r['coda_ardl']-r['y'])**2))<np.sqrt(np.mean((r['ardl']-r['y'])**2)) for r in rows)); res1['n_years']=len(rows)
# Diebold-Mariano style: paired mean of sq err diffs with firm-block (year) bootstrap
def sqe(m): return np.concatenate([(r[m]-r['y'])**2 for r in rows])
dif=sqe('coda_ardl')-sqe('ardl'); res1['coda_ardl_minus_ardl_mse']=float(dif.mean())
rng=np.random.default_rng(3); yrid=np.concatenate([np.full(len(r['y']),i) for i,r in enumerate(rows)]); bs=[]
for _ in range(2000):
    pick=rng.integers(0,len(rows),len(rows)); bs.append(np.concatenate([dif[yrid==p] for p in pick]).mean())
res1['dm_boot_ci90']=[float(np.percentile(bs,5)),float(np.percentile(bs,95))]
# --- target 2: next-year gross payout/NI (NI_next>0)
T2=D[D.pr_n.notna()&D.pr.notna()&(D.pr_n<20)].copy(); T2['lpr']=np.log(T2.pr); T2['lpr_n']=np.log(T2.pr_n.clip(lower=1e-6))
rows2=[]
for t in range(2016,2025):
    tr=T2[(T2.year<t)&(T2.P_n>0)]; te=T2[T2.year==t]
    if len(te)<5: continue
    r=dict(y=te.pr_n.values); r['clim']=np.full(len(te),tr.pr_n.mean()); r['ols']=ols_fit(tr,te,'pr_n',X); r['ardl']=ols_fit(tr,te,'pr_n',['pr']+X)
    # log-ratio (composition-balance) model: b1-style ln(P/NI) with Duan smearing, only P>0; zero-pattern via P_n>0 logit share
    trp=tr; m=sm.OLS(np.log(trp.pr_n),sm.add_constant(trp[['lpr']+X] if False else trp[['pr']+X],has_constant='add')).fit()
    tr2=tr.copy(); tr2['lp']=np.log(tr2.pr.clip(lower=1e-6))
    m=sm.OLS(np.log(tr2.pr_n),sm.add_constant(tr2[['lp']+X],has_constant='add')).fit(); te2=te.copy(); te2['lp']=np.log(te2.pr.clip(lower=1e-6))
    smear=np.mean(np.exp(m.resid)); r['logratio']=np.exp(m.predict(sm.add_constant(te2[['lp']+X],has_constant='add')).values)*smear
    pr_=r['ardl'].copy(); ns=0
    for k,(i,row) in enumerate(te.iterrows()):
        h=D[(D.id_rssd==row.id_rssd)&(D.year<=t)&D.pr.notna()&(D.pr<20)].sort_values('year')
        if len(h)>=7:
            try:
                yv=h.pr.values.astype(float); ex=h[X].values.astype(float)
                m_=SARIMAX(yv[1:],exog=ex[:-1],order=(1,0,0),trend='c').fit(disp=False); pr_[k]=m_.get_forecast(1,exog=ex[-1:]).predicted_mean[0]; ns+=1
            except Exception: pass
    r['sarimax']=pr_; r['nsx']=ns
    rows2.append(r)
y2=np.concatenate([r['y'] for r in rows2]); res2={m:float(np.sqrt(np.mean((np.concatenate([r[m] for r in rows2])-y2)**2))) for m in ['clim','ols','ardl','sarimax','logratio']}; res2['n']=int(len(y2)); res2['sarimax_firm_fits']=int(sum(r['nsx'] for r in rows2))
print('payout/NI RMSE',res2)
json.dump(dict(dividend_share=res1,payout_ni=res2),open('a3.json','w'),indent=1)
