import sys; sys.path.insert(0,'py')
import numpy as np, pandas as pd, json
from prep import load
rng=np.random.default_rng(7)
d=load(); k=d[(d.NI>0)&(d.R>0)].copy()   # 3 parts, zeros allowed in D,B
def stats(df,pos_only=False):
    S=df[['D','B','R']].values/df.NI.values[:,None]   # closed shares (sum 1)
    rawc=np.corrcoef(S[:,0],S[:,1])[0,1]
    return rawc
def stats_lr(df):
    q=df[(df.D>0)&(df.B>0)]
    L=np.log(q[['D','B','R']].values)
    # ilr balances: b1=sqrt(2/3)*ln(sqrt(DB)/R); b2=ln(D/B)/sqrt2 ; covariance of coordinates & lovell rho(D,B) given closure-invariant
    b1=np.sqrt(2/3)*(0.5*(L[:,0]+L[:,1])-L[:,2]); b2=(L[:,0]-L[:,1])/np.sqrt(2)
    clr=L-L.mean(1,keepdims=True)
    return dict(corr_b1_b2=float(np.corrcoef(b1,b2)[0,1]),rho_DB=float(1-np.var(L[:,0]-L[:,1])/(np.var(L[:,0])+np.var(L[:,1]))),corr_clrD_clrB=float(np.corrcoef(clr[:,0],clr[:,1])[0,1]),n=int(len(q)),
      var_lnDB=float(np.var(L[:,0]-L[:,1])),var_lnDR=float(np.var(L[:,0]-L[:,2])),var_lnBR=float(np.var(L[:,1]-L[:,2])))
obs_raw=stats(k); obs=stats_lr(k)
# null: within year, shuffle each of D,B,R (as amounts) independently, reclose by sum (NI replaced by D+B+R)
nr=[];nl={'corr_b1_b2':[],'rho_DB':[],'corr_clrD_clrB':[]}
yrs=k.year.values; idx=[np.where(yrs==y)[0] for y in np.unique(yrs)]
for _ in range(2000):
    kk=k.copy()
    for c in ['D','B','R']:
        v=(k[c]/k.NI).values.copy(); w=v.copy()
        for ix in idx: w[ix]=v[rng.permutation(ix)]
        kk[c]=w
    tot=kk.D+kk.B+kk.R; kk['D']=kk.D/tot; kk['B']=kk.B/tot; kk['R']=kk.R/tot; kk['NI']=1.0
    # shares closed over actual parts total
    S=kk[['D','B','R']].values/kk.NI.values[:,None]; nr.append(np.corrcoef(S[:,0],S[:,1])[0,1])
    s=stats_lr(kk)
    for c in nl: nl[c].append(s[c])
q=lambda a:[float(np.percentile(a,2.5)),float(np.percentile(a,97.5))]
res=dict(n_raw=int(len(k)),obs_raw_share_corr=float(obs_raw),null_raw_mean=float(np.mean(nr)),null_raw_band=q(nr),obs_lr=obs,
         null_lr_band={c:q(v) for c,v in nl.items()},null_lr_mean={c:float(np.mean(v)) for c,v in nl.items()})
print(json.dumps(res,indent=1))
# pure closure simulation (independent lognormal parts, equal variance) for home-field effect
sim=[]; 
for _ in range(200):
    P=np.exp(rng.normal(0,1,(300,3))); S=P/P.sum(1,keepdims=True); sim.append(np.corrcoef(S[:,0],S[:,1])[0,1])
res['closure_sim_raw_corr_mean_indep_parts']=float(np.mean(sim)); print('sim',np.mean(sim))
json.dump(res,open('a2.json','w'),indent=1)
