import json, time, warnings, numpy as np, pandas as pd, sys
sys.path.insert(0,'py'); from prep import load, MOCKS, FEATS, features
from ddsimca import ddsimca
from scipy.stats import chi2
import statsmodels.api as sm
warnings.filterwarnings('ignore')
CLASSES=[('C1','stated_cost_type','people'),('C2','stated_discretionary','mandatory'),('C3','stated_intent','grow')]
def fitflags(X,val):
    df=pd.concat([pd.Series(val,index=X.index,name='cls'),X],axis=1)
    m=ddsimca(df,ncomp=4,center=True,scale=True); r=m.predict(df,alpha=0.05,gamma=0.01)
    A=int(np.argmin(np.abs(r.D.mean(0)-0.95))); return pd.Series(~r.D[:,A],index=X.index),A
def feats_window(h,y0,y1,minlen=3):
    hh=h[(h.fiscal_year>=y0)&(h.fiscal_year<=y1)]
    out={}
    for pid,g in hh.sort_values('fiscal_year').groupby('program_id'):
        if len(g)<minlen: continue
        la=np.log(g.actual_usd.values); lb=np.log(g.budget_usd.values); yr=g.fiscal_year.values
        fte=g.headcount_fte.values; con=g.contractor_fte.values; tot=fte+con
        out[pid]=[float(np.mean(np.where(tot>0,con/np.where(tot>0,tot,1),0))),float(np.log(g.actual_usd.mean()/max(fte.mean(),0.1))),
                  float(np.std(np.diff(la),ddof=1)),float(np.polyfit(yr[-3:],la[-3:],1)[0]),float(np.std(la-lb,ddof=1)),float(la.mean())]
    return pd.DataFrame.from_dict(out,orient='index',columns=FEATS)
out={}
# ---------- A2 rolling windows ----------
a2=[]
for mock in MOCKS:
    F,lab,mis,drift,h=load(mock)
    yrs=sorted(h.fiscal_year.unique()); wins=[(y,y+2) for y in yrs if y+2<=yrs[-1]]
    for cid,col,val in CLASSES:
        flags={}
        for (y0,y1) in wins:
            Fw=feats_window(h,y0,y1); Fw=Fw[Fw.index.isin(lab.index[lab[col]==val])]
            flags[(y0,y1)]=fitflags(Fw,val)[0]
        first,last=flags[wins[0]],flags[wins[-1]]
        ids=first.index.intersection(last.index)
        moved=(~first[ids])&(last[ids])
        dr=np.array([i in drift for i in ids]); clean=np.array([(i not in drift) and (mis.get(i) is None) for i in ids])
        jac=[]
        for a,b in zip(wins[:-1],wins[1:]):
            s1=set(flags[a].index[flags[a]]); s2=set(flags[b].index[flags[b]]); jac.append(len(s1&s2)/max(1,len(s1|s2)))
        drift_field=np.array([drift[i]['field'] if i in drift else '' for i in ids])
        a2.append(dict(mock=mock,cls=cid,windows=[f'{a}-{b}' for a,b in wins],n=len(ids),n_drift=int(dr.sum()),
            drift_moved_rate=(float(moved.values[dr].mean()) if dr.sum() else None),clean_moved_rate=float(moved.values[clean].mean()),
            jaccard_adjacent=[round(j,3) for j in jac],flag_rate_by_window=[round(float(flags[w].mean()),4) for w in wins]))
out['A2']=a2
# ---------- A3 walk-forward ----------
def panel(h):
    d=h.sort_values(['program_id','fiscal_year']).copy(); d['a']=np.log(d.actual_usd); d['b']=np.log(d.budget_usd)
    d['a1']=d.groupby('program_id').a.shift(); d['b1']=d.groupby('program_id').b.shift(); return d
a3=[]
for mock in MOCKS:
    F,lab,mis,drift,h=load(mock)
    Ftr=feats_window(h,0,2023)
    flag=pd.Series(False,index=Ftr.index); n_in_class=pd.Series(0,index=Ftr.index)
    for cid,col,val in CLASSES:
        X=Ftr[Ftr.index.isin(lab.index[lab[col]==val])]; f,_=fitflags(X,val); flag[f.index[f]]=True
    d=panel(h); errs={k:[] for k in ['nochange','ols','ardl','sarimax']}; ids_all=[]; sar_fail=0; sar_n=0
    for ty in (2024,2025):
        tr=d[(d.fiscal_year<ty)].dropna(subset=['a1','b1']); te=d[(d.fiscal_year==ty)].dropna(subset=['a1','b1'])
        te=te[te.program_id.isin(Ftr.index)]
        Xo=sm.add_constant(tr[['a1','b']]); mo=sm.OLS(tr.a,Xo).fit()
        Xa=sm.add_constant(tr[['a1','b','b1']]); ma=sm.OLS(tr.a,Xa).fit()
        po=mo.predict(sm.add_constant(te[['a1','b']],has_constant='add')); pa=ma.predict(sm.add_constant(te[['a1','b','b1']],has_constant='add'))
        errs['nochange']+=list(np.abs(te.a-te.a1)); errs['ols']+=list(np.abs(te.a-po)); errs['ardl']+=list(np.abs(te.a-pa))
        for _,row in te.iterrows():
            g=d[(d.program_id==row.program_id)&(d.fiscal_year<ty)]
            sar_n+=1
            try:
                with warnings.catch_warnings(record=True) as w:
                    warnings.simplefilter('always')
                    mm=sm.tsa.SARIMAX(g.a.values,exog=g.b.values,order=(1,0,0),trend='c').fit(disp=False)
                    conv=mm.mle_retvals.get('converged',False)
                fc=float(mm.forecast(1,exog=[[row.b]])[0])
                if not conv or not np.isfinite(fc): sar_fail+=1
                errs['sarimax'].append(abs(row.a-fc) if np.isfinite(fc) else np.nan)
            except Exception: sar_fail+=1; errs['sarimax'].append(np.nan)
        ids_all+=list(te.program_id)
    E=pd.DataFrame(errs); E['pid']=ids_all; E['flag']=flag.reindex(E.pid).values
    k=int(flag.sum()); volscreen=set(Ftr.vol.sort_values(ascending=False).index[:k]); E['vol']=E.pid.isin(volscreen)
    rec=dict(mock=mock,n_programs=int(len(Ftr)),n_flag=k,sarimax_fits=sar_n,sarimax_nonconverged_or_failed=sar_fail)
    for mdl in errs:
        rec[mdl]=dict(all=float(E[mdl].median()),flag=float(E[E.flag][mdl].median()),unflag=float(E[~E.flag][mdl].median()),
                      ratio_flag=float(E[E.flag][mdl].median()/E[~E.flag][mdl].median()),ratio_volscreen=float(E[E.vol][mdl].median()/E[~E.vol][mdl].median()))
    a3.append(rec)
out['A3']=a3
out['A3_criteria']=dict(ardl_ratio_ge_1p5_both=all(r['ardl']['ratio_flag']>=1.5 for r in a3),beats_volscreen_both=all(r['ardl']['ratio_flag']>r['ardl']['ratio_volscreen'] for r in a3))
# ---------- A4 home-field reproduction ----------
tr=pd.read_csv('ddsimca-py/demo/Target_Train.csv',index_col=0)
m=ddsimca(tr,ncomp=10); r=m.predict(tr)
exp_Nh=[1,1,1,1,2,2,2,2,3,3]; exp_Nq=[7,4,4,3,3,3,6,6,5,12]; exp_eig=[1.134,0.503,0.085,0.073,0.024,0.013,0.011,0.006,0.004,0.003]
exp_sens=[0.923,0.923,0.942,0.923,0.923,0.923,0.923,0.981,0.942,0.962]
got=dict(Nh=m.hParams['classic'][1].tolist(),Nq=m.qParams['classic'][1].tolist(),eig=[round(float(x),3) for x in m.eigenvals],sens=[round(float(x),3) for x in r.D.mean(0)])
out['A4']=dict(dataset='ddsimca-py demo/Target_Train.csv (Oregano, 52 x 649)',expected=dict(Nh=exp_Nh,Nq=exp_Nq,eig=exp_eig,sens=exp_sens),got=got,
   match=dict(Nh=got['Nh']==exp_Nh,Nq=got['Nq']==exp_Nq,eig=got['eig']==exp_eig,sens=got['sens']==exp_sens))
# ---------- A5 parity + timing ----------
F,lab,mis,drift,h=load('Corning_mock'); X=F[lab.stated_cost_type=='people']
df=pd.concat([pd.Series('people',index=X.index,name='cls'),X],axis=1)
m=ddsimca(df,ncomp=4,center=True,scale=True); r=m.predict(df)
Z=X.values; mu=Z.mean(0); sd=Z.std(0,ddof=1); Zs=(Z-mu)/(sd+np.finfo(float).eps)
U,s,Vt=np.linalg.svd(Zs,full_matrices=False); lam=s**2/(len(Z)-1)
maxd={}
for A in range(1,5):
    T=Zs@Vt[:A].T; Hm=((T**2)/lam[:A]).sum(1); E=Zs-T@Vt[:A]; Qm=(E**2).sum(1)
    def mom(u):
        u0=u.mean(); Nu=max(1,min(250,round(2*u0**2/u.var(ddof=1)))); return u0,Nu
    h0,Nh=mom(Hm); q0,Nq=mom(Qm); Fm=Hm/h0*Nh+Qm/q0*Nq; ecrit=chi2.ppf(0.95,Nh+Nq)
    maxd[A]=dict(h=float(np.max(np.abs(Hm-r.H[:,A-1]))),q=float(np.max(np.abs(Qm-r.Q[:,A-1]))),F=float(np.max(np.abs(Fm-r.F[:,A-1]))),
                 decisions_equal=bool(np.array_equal(Fm<ecrit,r.D[:,A-1])),Nh=[Nh,float(m.hParams['classic'][1][A-1])],Nq=[Nq,float(m.qParams['classic'][1][A-1])])
t=[]
for _ in range(5):
    t0=time.perf_counter()
    for mock in MOCKS:
        F,lab,_,_,_=load(mock)
        for cid,col,val in CLASSES: fitflags(F[lab[col]==val],val)
    t.append(time.perf_counter()-t0)
# scale timing: synthetic 100k x 6 and 20k x 200
rng=np.random.default_rng(1); tt={}
for n,p in [(100000,6),(20000,200)]:
    Xs=pd.DataFrame(rng.standard_normal((n,p))); df=pd.concat([pd.Series('c',index=Xs.index,name='cls'),Xs],axis=1)
    t0=time.perf_counter(); mm=ddsimca(df,ncomp=min(4,p-1),center=True,scale=True); rr=mm.predict(df); tt[f'{n}x{p}']=time.perf_counter()-t0
out['A5']=dict(parity_max_abs=maxd,timing_all_6_models_incl_loading_s=dict(median=float(np.median(t)),runs=[round(x,3) for x in t]),timing_synthetic_s=tt,
   note='load() re-reads CSVs; most of the time is pandas feature building')
json.dump(out,open('out/a2_a5.json','w'),indent=1,default=lambda o: o.item() if hasattr(o,'item') else str(o))
print(json.dumps(out,indent=1,default=lambda o: o.item() if hasattr(o,'item') else str(o))[:6000])
