import json, warnings, numpy as np, pandas as pd, statsmodels.api as sm
from scipy.optimize import minimize_scalar, brentq
from statsmodels.tsa.statespace.sarimax import SARIMAX
warnings.filterwarnings('ignore'); rng=np.random.default_rng(20261208)
def fu(phi,w): phi=np.asarray(phi,float); return 1+phi-(1+phi**w)**(1/w)
def fit_w(phi,y,lo=1.0001,hi=30):
    r=minimize_scalar(lambda w: np.sum((y-fu(phi,w))**2),bounds=(lo,hi),method='bounded',options={'xatol':1e-6}); return r.x
def r2(y,f): return 1-np.sum((y-f)**2)/np.sum((y-y.mean())**2)
P=pd.read_csv('py/q3_pim_panel.csv'); Y=pd.read_csv('py/y9c_payouts.csv')
Y=Y.rename(columns={'RSSD9001':'id_rssd'}); Y['E']=Y.BHCK4460.fillna(0)+Y.BHCK4783.fillna(0); Y['NI']=Y.BHCK4340
Y['y9']=np.where(Y.NI>0,Y.E/Y.NI,np.nan)
d=P[['year','id_rssd','disclosure_legal_name','cet1_start','cet1_min','drawdown','income_pretax_net_rate','scb','rwa']].merge(
   Y[['id_rssd','year','E','NI']],on=['id_rssd','year'],how='left')
lag=Y[['id_rssd','year','y9']].copy(); lag['year']+=1; d=d.merge(lag.rename(columns={'y9':'ylag'}),on=['id_rssd','year'],how='left')
nx=Y[['id_rssd','year','E','NI']].copy(); nx['year']-=1; d=d.merge(nx.rename(columns={'E':'E_n','NI':'NI_n'}),on=['id_rssd','year'],how='left')
n0=len(d)
d['H']=np.maximum(d.cet1_min-4.5,0)/100*d.rwa; d['phi']=d.H/d.NI; d['y']=d.E/d.NI
keep=(d.NI>0)&d.rwa.notna()&d.cet1_min.notna()
d=d[keep].copy(); n1=len(d); d=d[(d.y<=3)&(d.phi<=20)].copy(); n2=len(d)
for c,n in [('drawdown','dd_z'),('income_pretax_net_rate','pt_z')]:
    d[n]=d.groupby('year')[c].transform(lambda s:(s-s.mean())/s.std(ddof=0))
R=dict(data=dict(rows_panel=n0,after_NI_pos_and_fields=n1,after_y_le3_phi_le20=n2,firms=int(d.id_rssd.nunique()),
  years=[int(d.year.min()),int(d.year.max())],share_phi_lt1=float((d.phi<1).mean()),
  share_y_gt1=float((d.y>1).mean()),share_y_gt_phi=float((d.y>d.phi).mean()),phi_median=float(d.phi.median()),y_median=float(d.y.median())))
d.to_csv('out/budyko_panel.csv',index=False)
# ---------- A1 pooled fit + regimes
w=fit_w(d.phi.values,d.y.values); f=fu(d.phi.values,w)
ols=sm.OLS(d.y,sm.add_constant(d[['phi']])).fit(); ols3=sm.OLS(d.y,sm.add_constant(d[['cet1_min','drawdown','income_pretax_net_rate']])).fit()
def slopes(dd):
    a=dd[dd.phi<1]; b=dd[dd.phi>=1]
    s1=np.polyfit(a.phi,a.y,1)[0] if len(a)>5 else np.nan; s2=np.polyfit(b.phi,b.y,1)[0] if len(b)>5 else np.nan; return s1,s2
s1,s2=slopes(d); firms=d.id_rssd.unique(); bs=[]
for _ in range(2000):
    pk=rng.choice(firms,len(firms)); dd=pd.concat([d[d.id_rssd==i] for i in pk]); a,b=slopes(dd); bs.append((a,b,a/b if b!=0 else np.nan))
bs=np.array(bs)
# derivative: response of y to 1pt SCB (headroom -1% RWA) at regime medians
def dfu(phi,w): return 1-phi**(w-1)*(1+phi**w)**(1/w-1)
med_lo=d[d.phi<1]; med_hi=d[d.phi>=1]
def resp(sub):  # dy for headroom -0.01*RWA => dphi = -0.01*rwa/NI
    dphi=-0.01*sub.rwa/sub.NI; return float(np.median(dfu(sub.phi,w)*dphi)), float(np.median(ols.params['phi']*dphi))
R['A1']=dict(omega=w,r2_fu=r2(d.y.values,f),mae_fu=float(np.mean(abs(d.y-f))),r2_ols_phi=ols.rsquared,ols_phi_slope=float(ols.params['phi']),
  ols_phi_p=float(ols.pvalues['phi']),r2_ols_std3=ols3.rsquared,slope_phi_lt1=s1,slope_phi_ge1=s2,ratio=s1/s2 if s2 else None,
  ratio_ci90=[float(np.nanpercentile(bs[:,2],5)),float(np.nanpercentile(bs[:,2],95))],slope_lt1_ci90=[float(np.percentile(bs[:,0],5)),float(np.percentile(bs[:,0],95))],
  slope_ge1_ci90=[float(np.percentile(bs[:,1],5)),float(np.percentile(bs[:,1],95))],n_lt1=int(len(med_lo)),n_ge1=int(len(med_hi)),
  scb1pt_response_lt1_fu_vs_ols=resp(med_lo),scb1pt_response_ge1_fu_vs_ols=resp(med_hi))
# ---------- A5 omega by year + LOYO
yrs=sorted(d.year.unique()); wy={}; 
for t in yrs:
    s=d[d.year==t]; ww=fit_w(s.phi.values,s.y.values); b=[]
    fi=s.id_rssd.unique()
    for _ in range(500):
        pk=rng.choice(len(s),len(s)); b.append(fit_w(s.phi.values[pk],s.y.values[pk]))
    wy[int(t)]=dict(omega=ww,ci90=[float(np.percentile(b,5)),float(np.percentile(b,95))],n=int(len(s)),r2=r2(s.y.values,fu(s.phi.values,ww)),mean_y=float(s.y.mean()),median_phi=float(s.phi.median()))
loyo={int(t):fit_w(d[d.year!=t].phi.values,d[d.year!=t].y.values) for t in yrs}
pre=[wy[t]['omega'] for t in range(2014,2020) if t in wy]
R['A5']=dict(by_year=wy,loyo=loyo,loyo_range=[min(loyo.values()),max(loyo.values())],pre_2014_2019_range=[min(pre),max(pre)],
  omega2020_below_all_pre=bool(wy[2020]['omega']<min(pre)),omega2021_below_all_pre=bool(wy[2021]['omega']<min(pre)))
# ---------- A2 era decomposition (Wang & Hejazi 2011)
def era(lo,hi):
    s=d[(d.year>=lo)&(d.year<=hi)].groupby('id_rssd').agg(E=('E','sum'),NI=('NI','sum'),H=('H','sum'),n=('year','size'),name=('disclosure_legal_name','last'))
    s['phi']=s.H/s.NI; s['y']=s.E/s.NI; return s
e1=era(2014,2019); e2=era(2021,2025); both=e1.join(e2,lsuffix='1',rsuffix='2',how='inner'); both=both[(both.n1>=2)&(both.n2>=2)]
w1=fit_w(e1.phi.values,e1.y.values); w2=fit_w(e2.phi.values,e2.y.values)
def implied(phi,y):
    try:
        if y>=min(1,phi)-1e-9: return np.nan
        return brentq(lambda w: fu(phi,w)-y,1.0001,200)
    except Exception: return np.nan
both['w1i']=[implied(p,yv) for p,yv in zip(both.phi1,both.y1)]
both['w1u']=both.w1i.fillna(w1)  # firms off-envelope get pooled era-1 omega (noted)
both['clim_pooled']=fu(both.phi2,w1)-fu(both.phi1,w1); both['dy']=both.y2-both.y1
both['clim_firm']=fu(both.phi2,both.w1u)-both.y1; both['beh_firm']=both.y2-fu(both.phi2,both.w1u)
long=pd.concat([both[['phi1','y1']].rename(columns={'phi1':'phi','y1':'y'}).assign(era=0),both[['phi2','y2']].rename(columns={'phi2':'phi','y2':'y'}).assign(era=1)])
o=sm.OLS(long.y,sm.add_constant(long[['phi','era']])).fit()
std_clim=float(o.params['phi']*(both.phi2-both.phi1).mean()); std_beh=float(o.params['era'])
def bsdec():
    out=[]
    for _ in range(2000):
        b=both.sample(len(both),replace=True,random_state=int(rng.integers(1e9))); out.append((b.clim_firm.mean(),b.beh_firm.mean()))
    return np.array(out)
bd=bsdec()
R['A2']=dict(n_firms=int(len(both)),omega_era1=w1,omega_era2=w2,n_era1=int(len(e1)),n_era2=int(len(e2)),off_envelope_era1=int(both.w1i.isna().sum()),
  mean_dy=float(both.dy.mean()),budyko_curve_part=float(both.clim_firm.mean()),budyko_behaviour_part=float(both.beh_firm.mean()),
  curve_ci90=[float(np.percentile(bd[:,0],5)),float(np.percentile(bd[:,0],95))],beh_ci90=[float(np.percentile(bd[:,1],5)),float(np.percentile(bd[:,1],95))],
  ols_slope=float(o.params['phi']),ols_curve_part=std_clim,ols_behaviour_part=std_beh,ols_era_p=float(o.pvalues['era']),
  mean_phi1=float(both.phi1.mean()),mean_phi2=float(both.phi2.mean()),
  firms=both.reset_index()[['name1','phi1','y1','phi2','y2','clim_firm','beh_firm']].round(3).to_dict('records'))
# ---------- A4 nulls
def stat(dd): ww=fit_w(dd.phi.values,dd.y.values); return r2(dd.y.values,fu(dd.phi.values,ww))
obs=stat(d); perm=[];shift=[]
for _ in range(999):
    q=d.copy(); q['phi']=q.groupby('year')['phi'].transform(lambda s: rng.permutation(s.values)); perm.append(stat(q))
    q=d.copy().sort_values(['id_rssd','year'])
    q['phi']=q.groupby('id_rssd')['phi'].transform(lambda s: np.roll(s.values,int(rng.integers(1,len(s)))) if len(s)>1 else s.values); shift.append(stat(q))
R['A4']=dict(r2_obs=obs,perm_p=float((1+np.sum(np.array(perm)>=obs))/1000),perm_q95=float(np.percentile(perm,95)),perm_median=float(np.median(perm)),
  shift_p=float((1+np.sum(np.array(shift)>=obs))/1000),shift_q95=float(np.percentile(shift,95)),shift_median=float(np.median(shift)))
# ---------- A6 timing
dn=d[(d.NI_n>0)].copy(); dn['y_n']=dn.E_n/dn.NI_n; dn=dn[dn.y_n<=3]
wn=fit_w(dn.phi.values,dn.y_n.values); ws=fit_w(dn.phi.values,dn.y.values)
R['A6']=dict(n=int(len(dn)),same_year=dict(omega=ws,r2=r2(dn.y.values,fu(dn.phi.values,ws))),next_year=dict(omega=wn,r2=r2(dn.y_n.values,fu(dn.phi.values,wn))))
# ---------- A3 walk-forward
X=['phi','dd_z','pt_z']; rows=[]
def olsp(tr,te,cols,y='y'): m=sm.OLS(tr[y],sm.add_constant(tr[cols],has_constant='add')).fit(); return m.predict(sm.add_constant(te[cols],has_constant='add')).values
D3=d[d.ylag.notna()&(d.ylag<=3)].copy()
for t in range(2016,2026):
    tr=D3[D3.year<t]; te=D3[D3.year==t]
    if len(te)<5: continue
    r=dict(t=t,y=te.y.values,clim=np.full(len(te),tr.y.mean()),ols=olsp(tr,te,X),ardl=olsp(tr,te,['ylag']+X))
    wt=fit_w(tr.phi.values,tr.y.values); r['fu']=fu(te.phi.values,wt)
    tr2=tr.assign(F=fu(tr.phi.values,wt)); te2=te.assign(F=r['fu']); r['fu_ardl']=olsp(tr2,te2,['F','ylag'])
    sx=r['ardl'].copy(); ns=0
    for k,(i,row) in enumerate(te.iterrows()):
        h=D3[(D3.id_rssd==row.id_rssd)&(D3.year<=t)].sort_values('year')
        if len(h)>=7:
            try:
                yv=h.y.values.astype(float); ex=h[X].values.astype(float)
                m=SARIMAX(yv[:-1],exog=ex[:-1],order=(1,0,0),trend='c').fit(disp=False); sx[k]=m.get_forecast(1,exog=ex[-1:]).predicted_mean[0]; ns+=1
            except Exception: pass
    r['sarimax']=sx; r['nsx']=ns; rows.append(r)
M=['clim','ols','ardl','sarimax','fu','fu_ardl']; yy=np.concatenate([r['y'] for r in rows])
rmse={m:float(np.sqrt(np.mean((np.concatenate([r[m] for r in rows])-yy)**2))) for m in M}
mae={m:float(np.mean(abs(np.concatenate([r[m] for r in rows])-yy))) for m in M}
def dmci(a,b):
    dif=[(r[a]-r['y'])**2-(r[b]-r['y'])**2 for r in rows]; bs=[]
    for _ in range(2000):
        pk=rng.integers(0,len(rows),len(rows)); bs.append(np.concatenate([dif[p] for p in pk]).mean())
    return float(np.concatenate(dif).mean()),[float(np.percentile(bs,5)),float(np.percentile(bs,95))]
R['A3']=dict(n=int(len(yy)),years=[r['t'] for r in rows],rmse=rmse,mae=mae,sarimax_firm_fits=int(sum(r['nsx'] for r in rows)),
  fu_vs_ols=dmci('fu','ols'),fuardl_vs_ardl=dmci('fu_ardl','ardl'),fuardl_vs_sarimax=dmci('fu_ardl','sarimax'),
  years_fuardl_beats_ardl=int(sum(np.mean((r['fu_ardl']-r['y'])**2)<np.mean((r['ardl']-r['y'])**2) for r in rows)))
json.dump(R,open('out/results.json','w'),indent=1,default=float)
print(json.dumps({k:v for k,v in R.items() if k!='A2'},indent=1,default=float)[:6000]); print({k:v for k,v in R['A2'].items() if k!='firms'})
