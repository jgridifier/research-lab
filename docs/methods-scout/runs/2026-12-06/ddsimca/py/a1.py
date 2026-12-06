import json, time, warnings, numpy as np, pandas as pd, sys
sys.path.insert(0,'py'); from prep import load, MOCKS, FEATS
from ddsimca import ddsimca
from scipy.stats import chi2
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
warnings.filterwarnings('ignore')
CLASSES=[('C1','stated_cost_type','people','stated_people_actually_vendor'),
         ('C2','stated_discretionary','mandatory','stated_mandatory_actually_discretionary'),
         ('C3','stated_intent','grow','stated_growth_actually_declining')]
NEG=('stated_transform_actually_run','stated_run_actually_transform')
ALPHA=0.05
def fit_class(X, name, lim='classic'):
    df=pd.concat([pd.Series(name,index=X.index,name='cls'),X],axis=1)
    m=ddsimca(df,ncomp=min(4,X.shape[1]-1),center=True,scale=True)
    r=m.predict(df,lim_type=lim,alpha=ALPHA,gamma=0.01)
    sens=r.D.mean(axis=0)  # accepted share per A
    A=int(np.argmin(np.abs(sens-0.95)))  # rigorous choice, members only
    return m,r,A,sens
def maha_flags(X):
    Z=X.values; mu=Z.mean(0); S=np.cov(Z,rowvar=False)
    d=np.einsum('ij,jk,ik->i',Z-mu,np.linalg.pinv(S),Z-mu)
    return d>chi2.ppf(0.95,Z.shape[1])
def logit_scores(F,y):
    p=np.zeros(len(y)); skf=StratifiedKFold(5,shuffle=True,random_state=20261206)
    for tr,te in skf.split(F,y):
        clf=make_pipeline(StandardScaler(),LogisticRegression(max_iter=2000)); clf.fit(F.iloc[tr],y[tr]); p[te]=clf.predict_proba(F.iloc[te])[:,1]
    return p
rng=np.random.default_rng(20261206)
res={'prereg':'PREREG.md (2026-12-06 ~2:27 PM ET)','alpha':ALPHA,'cells':[]}
store={}
t0=time.time()
for mock in MOCKS:
    F,lab,mis,drift,_=load(mock)
    for cid,col,val,target in CLASSES:
        mem=lab[col]==val; X=F[mem]
        m,r,A,sens=fit_class(X,val)
        flag=~r.D[:,A]
        mr,rr,Ar,sensr=fit_class(X,val,'robust'); flag_r=~rr.D[:,Ar]
        ids=X.index
        tmis=np.array([mis.get(i) for i in ids],dtype=object)
        clean=np.array([(mis.get(i) is None) and (i not in drift) for i in ids])
        pos=tmis==target
        negc=np.isin(tmis,NEG)
        mf=maha_flags(X)
        y=mem.values.astype(int); ps=pd.Series(logit_scores(F,y),index=F.index)[ids].values
        k=int(flag.sum()); lf=np.zeros(len(ids),bool); lf[np.argsort(ps)[:k]]=True
        rec=float(flag[pos].mean()) if pos.sum() else None
        # null: random subsets of members of size npos
        npos=int(pos.sum())
        null=np.array([flag[rng.choice(len(ids),npos,replace=False)].mean() for _ in range(9999)]) if npos else np.array([])
        pnull=float((1+(null>=rec).sum())/(1+len(null))) if npos else None
        cell=dict(mock=mock,cls=cid,label=f'{col}={val}',n_members=int(mem.sum()),A=A+1,train_sens_by_A=[round(float(s),4) for s in sens],
          n_flag=k,n_pos=npos,n_clean=int(clean.sum()),n_negctrl=int(negc.sum()),
          clean_flag_rate=float(flag[clean].mean()),recall=rec,lift=(rec/flag[clean].mean() if rec is not None and flag[clean].mean()>0 else None),p_null=pnull,
          negctrl_flag_rate=(float(flag[negc].mean()) if negc.sum() else None),
          robust=dict(A=Ar+1,clean_flag_rate=float(flag_r[clean].mean()),recall=(float(flag_r[pos].mean()) if npos else None)),
          maha=dict(clean_flag_rate=float(mf[clean].mean()),recall=(float(mf[pos].mean()) if npos else None),n_flag=int(mf.sum())),
          logit_matched=dict(recall=(float(lf[pos].mean()) if npos else None),clean_flag_rate=float(lf[clean].mean())),
          precision=float(pos[flag].mean()) if k else None,
          other_mismatch_flag_rate=float(flag[(tmis!=None)&(~pos)&(~negc)].mean()) if ((tmis!=None)&(~pos)&(~negc)).sum() else None)
        hs=r.H[:,A]/r.hParams[0][A]*r.hParams[1][A]; qs=r.Q[:,A]/r.qParams[0][A]*r.qParams[1][A]
        od_dom=qs>hs
        cell['exploratory_od_dominant_share']=dict(flagged_pos=(float(od_dom[flag&pos].mean()) if (flag&pos).sum() else None),flagged_clean=(float(od_dom[flag&clean].mean()) if (flag&clean).sum() else None))
        # exploratory (not pre-registered): tutorial-style outlier removal (gamma=0.01) then retrain once, same A rule
        keep=r.R[:,A]!=2
        if keep.sum()<len(keep):
            df2=pd.concat([pd.Series(val,index=X.index[keep],name='cls'),X[keep]],axis=1)
            m2=ddsimca(df2,ncomp=4,center=True,scale=True)
            r2t=m2.predict(df2,alpha=ALPHA,gamma=0.01); A2=int(np.argmin(np.abs(r2t.D.mean(0)-0.95)))
            r2=m2.predict(pd.concat([pd.Series(val,index=X.index,name='cls'),X],axis=1),alpha=ALPHA,gamma=0.01); f2=~r2.D[:,A2]
            cell['exploratory_outlier_removal']=dict(n_removed=int((~keep).sum()),A=A2+1,clean_flag_rate=float(f2[clean].mean()),recall=(float(f2[pos].mean()) if npos else None))
        else: cell['exploratory_outlier_removal']=dict(n_removed=0)
        res['cells'].append(cell); print(json.dumps(cell)[:600])
        H=r.H[:,A]; Q=r.Q[:,A]; h0,Nh=r.hParams; q0,Nq=r.qParams; f0,Nf=r.fParams
        store[f'{mock}_{cid}']=dict(ids=list(ids),h=(H/h0[A]).tolist(),q=(Q/q0[A]).tolist(),Nh=float(Nh[A]),Nq=float(Nq[A]),Nf=float(Nf[A]),
          flag=flag.tolist(),pos=pos.tolist(),clean=clean.tolist(),negc=negc.tolist(),maha=mf.tolist(),mis=[x if x else '' for x in tmis])
res['seconds_total']=time.time()-t0
C=res['cells']
P1a=sum(0.025<=c['clean_flag_rate']<=0.075 for c in C); P1b=sum(abs(c['clean_flag_rate']-0.05)<abs(c['maha']['clean_flag_rate']-0.05) for c in C)
P2a=sum((c['lift'] or 0)>=3 for c in C); P2b=sum((c['recall'] or 0)>=(c['logit_matched']['recall'] or 0) for c in C)
neg_n=sum(c['n_negctrl'] for c in C); neg_f=sum((c['negctrl_flag_rate'] or 0)*c['n_negctrl'] for c in C)
clean_n=sum(c['n_clean'] for c in C); clean_f=sum(c['clean_flag_rate']*c['n_clean'] for c in C)
res['criteria']=dict(P1_calibrated_cells=int(P1a),P1_closer_than_maha=int(P1b),P2_lift3_cells=int(P2a),P2_ge_logit=int(P2b),
  P3_negctrl_rate=neg_f/neg_n,P3_clean_rate=clean_f/clean_n,P3_ratio=(neg_f/neg_n)/(clean_f/clean_n),
  P1=bool(P1a>=4 and P1b>=4),P2=bool(P2a>=4 and P2b>=4),P3=bool((neg_f/neg_n)<=2*(clean_f/clean_n)))
print(json.dumps(res['criteria'],indent=1))
json.dump(res,open('out/a1.json','w'),indent=1); json.dump(store,open('out/a1_points.json','w'))
