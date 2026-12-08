import json, numpy as np, pandas as pd, subprocess
from fuc import fu, fit_w, fit_w_mae_grid, r2
d=pd.read_csv('out/budyko_panel.csv'); S={}
# parity on budykoR testdata
t=pd.read_csv('r/budykoR_testdata.csv'); t=t[~(t['AET.P']>t['PET.P'])&(t['PET.P']<=20)]
S['parity_testdata']=dict(py_nls=fit_w(t['PET.P'].values,t['AET.P'].values),py_mae_grid=fit_w_mae_grid(t['PET.P'].values,t['AET.P'].values),R_nls=2.001006,R_mae=2.05)
# our data parity: write for R (budykoR drops y>phi itself)
d[['phi','y']].rename(columns={'phi':'PET.P','y':'AET.P'}).to_csv('r/q3_budyko_xy.csv',index=False)
out=subprocess.run([ '/home/box/mamba/envs/rscout/bin/Rscript','-e','suppressMessages(library(budyko));x=read.csv("r/q3_budyko_xy.csv",check.names=FALSE);f=budyko_fit(data=x,method="Fu",silent=TRUE);g=budyko_fit(data=x,method="Fu",dif="mae",silent=TRUE);cat(f[1,1],f[2,1],f[3,1],g[1,1],g[2,1],"\n")'],capture_output=True,text=True)
v=[float(z) for z in out.stdout.split()]; dd=d[~(d.y>d.phi)]
S['parity_q3']=dict(R_nls=v[0],R_nls_mae=v[1],R_nls_rsq=v[2],R_mae_grid=v[3],py_nls=fit_w(dd.phi.values,dd.y.values),py_mae_grid=fit_w_mae_grid(dd.phi.values,dd.y.values),n_used=int(len(dd)),stderr=out.stderr[-300:])
# post-hoc sensitivity 1: long-term firm means (Budyko's home scale), firms with >=4 tested years
g=d.groupby('id_rssd').agg(E=('E','sum'),NI=('NI','sum'),H=('H','sum'),n=('year','size')); g=g[g.n>=4]; g['phi']=g.H/g.NI; g['y']=g.E/g.NI
w=fit_w(g.phi.values,g.y.values); S['longterm_means']=dict(n_firms=int(len(g)),omega=w,r2=r2(g.y.values,fu(g.phi.values,w)),share_phi_lt1=float((g.phi<1).mean()),median_y=float(g.y.median()),median_phi=float(g.phi.median()))
# post-hoc sensitivity 2: SCB-era spot headroom (start CET1 - 4.5 - SCB), 2021-2025; no G-SIB surcharge in the panel -> overstated for G-SIBs
s=d[(d.year>=2021)&d.scb.notna()].copy(); s['H2']=np.maximum(s.cet1_start-4.5-s.scb,0)/100*s.rwa; s['phi2']=s.H2/s.NI
w2=fit_w(s.phi2.values,s.y.values); S['scb_headroom_2021_2025']=dict(n=int(len(s)),median_phi=float(s.phi2.median()),share_phi_lt1=float((s.phi2<1).mean()),omega=w2,r2=r2(s.y.values,fu(s.phi2.values,w2)),
  slope_lt1=float(np.polyfit(s[s.phi2<1].phi2,s[s.phi2<1].y,1)[0]) if (s.phi2<1).sum()>5 else None,n_lt1=int((s.phi2<1).sum()),
  slope_ge1=float(np.polyfit(s[s.phi2>=1].phi2,s[s.phi2>=1].y,1)[0]))
# retention gap: 1 - y / min(1,phi)
env=np.minimum(1,d.phi); S['retention_gap']=dict(median=float(np.median(1-d.y/env)),share_within_10pct_of_envelope=float(np.mean(d.y>=0.9*env)),
  by_era={k:float(np.median((1-d.y/env)[m])) for k,m in [('2013-2019',d.year<=2019),('2020-2021',(d.year>=2020)&(d.year<=2021)),('2022-2025',d.year>=2022)]})
json.dump(S,open('out/sens_parity.json','w'),indent=1,default=float); print(json.dumps(S,indent=1,default=float))
