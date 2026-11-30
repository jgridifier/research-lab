import sys; sys.path.insert(0,'py')
import numpy as np, pandas as pd, json, statsmodels.api as sm
from prep import load
rng=np.random.default_rng(1130)
d=load(); X=['dd_z','pt_z','ll_z']; out={}
def fit(df,y,cols):
    df=df.dropna(subset=[y]+cols)
    Z=pd.concat([df[cols],pd.get_dummies(df.year,prefix='y',drop_first=True,dtype=float)],axis=1)
    m=sm.OLS(df[y],sm.add_constant(Z)).fit(cov_type='cluster',cov_kwds=dict(groups=df.id_rssd))
    return m,df
def perm_p(df,y,cols,nperm=4999):
    # within-year shuffle of the covariate ROWS (jointly), t of each covariate vs observed
    df=df.dropna(subset=[y]+cols).copy(); yrs=df.year.values; Zy=pd.get_dummies(df.year,drop_first=True,dtype=float).values
    yv=df[y].values; M=np.column_stack([np.ones(len(df)),Zy])
    def tstats(Xc):
        A=np.column_stack([Xc,M]); beta,res,rk,_=np.linalg.lstsq(A,yv,rcond=None); r=yv-A@beta
        s2=r@r/(len(yv)-A.shape[1]); cov=s2*np.linalg.inv(A.T@A); return beta[:len(cols)]/np.sqrt(np.diag(cov)[:len(cols)])
    Xo=df[cols].values; to=tstats(Xo); cnt=np.zeros(len(cols)); idx={y_:np.where(yrs==y_)[0] for y_ in np.unique(yrs)}
    for _ in range(nperm):
        Xp=Xo.copy()
        for ix in idx.values(): Xp[ix]=Xo[rng.permutation(ix)]
        cnt+=np.abs(tstats(Xp))>=np.abs(to)-1e-12
    return to,(cnt+1)/(nperm+1)
res={}
for y in ['b1','b2','pr','dsh']:
    m,df=fit(d,y,X); to,pp=perm_p(d,y,X)
    res[y]=dict(n=int(len(df)),coef={c:float(m.params[c]) for c in X},t_cluster={c:float(m.tvalues[c]) for c in X},perm_p={c:float(p) for c,p in zip(X,pp)},r2=float(m.rsquared))
    for lab,sub in [('2013-19',d[d.year<=2019]),('2020-25',d[d.year>=2020])]:
        m2,df2=fit(sub,y,X); res[y][lab]=dict(n=int(len(df2)),coef={c:float(m2.params[c]) for c in X},t={c:float(m2.tvalues[c]) for c in X})
    print(y,res[y]['n'],{c:(round(res[y]['coef'][c],3),round(res[y]['t_cluster'][c],2),round(res[y]['perm_p'][c],4)) for c in X})
# zero patterns (essential zeros) among NI>0
k=d[d.NI>0].copy(); k['Bpos']=(k.B>0).astype(float); k['Dpos']=(k.D>0).astype(float); k['Rneg']=(k.R<=0).astype(float)
zp={}
for y in ['Bpos','Dpos','Rneg']:
    Z=pd.concat([k[X],pd.get_dummies(k.year,prefix='y',drop_first=True,dtype=float)],axis=1)
    try:
        m=sm.Logit(k[y],sm.add_constant(Z)).fit(disp=0,cov_type='cluster',cov_kwds=dict(groups=k.id_rssd))
        zp[y]=dict(n=int(len(k)),rate=float(k[y].mean()),coef={c:float(m.params[c]) for c in X},t={c:float(m.tvalues[c]) for c in X})
    except Exception as e: zp[y]=dict(err=str(e))
    print(y,zp[y].get('rate'),{c:round(zp[y]['coef'][c],2) for c in X} if 'coef' in zp[y] else zp[y])
res['zero_patterns']=zp
# leave-one-year-out sign stability for b1,b2
loyo={}
for y in ['b1','b2']:
    sg={c:[] for c in X}
    for yr in sorted(d.year.unique()):
        m,_=fit(d[d.year!=yr],y,X)
        for c in X: sg[c].append(float(m.params[c]))
    loyo[y]={c:dict(min=min(v),max=max(v),same_sign=bool(all(np.sign(v)==np.sign(res[y]['coef'][c])))) for c,v in sg.items()}
res['loyo']=loyo; print(loyo)
# standard method: OLS payout/NI raw and trimmed(8 most extreme), dd coefficient; and b1 trimmed same firms
m_raw,dfr=fit(d,'pr',X); ext=dfr.reindex(dfr.pr.sub(dfr.pr.median()).abs().sort_values(ascending=False).index[:8]).index
m_tr,_=fit(d.drop(index=ext),'pr',X); m_b1t,_=fit(d.drop(index=ext),'b1',X)
res['trim']=dict(pr_dd_raw=float(m_raw.params['dd_z']),pr_dd_trim=float(m_tr.params['dd_z']),b1_dd=float(res['b1']['coef']['dd_z']),b1_dd_trim=float(m_b1t.params['dd_z']),
  pr_pt_raw=float(m_raw.params['pt_z']),pr_pt_trim=float(m_tr.params['pt_z']),b1_pt=float(res['b1']['coef']['pt_z']),b1_pt_trim=float(m_b1t.params['pt_z']),max_pr=float(dfr.pr.max()))
print(res['trim'])
# SCB 2021-25
s=d[(d.year>=2021)&d.scb.notna()]; sr={}
for y in ['b1','b2','pr','dsh']:
    m,df=fit(s,y,X+['scb_z']); sr[y]=dict(n=int(len(df)),coef={c:float(m.params[c]) for c in X+['scb_z']},t={c:float(m.tvalues[c]) for c in X+['scb_z']})
    print('scb',y,len(df),{c:(round(sr[y]['coef'][c],2),round(sr[y]['t'][c],1)) for c in X+['scb_z']})
res['scb']=sr
json.dump(res,open('a1.json','w'),indent=1)
