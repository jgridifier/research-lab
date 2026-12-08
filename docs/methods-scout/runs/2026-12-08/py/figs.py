import json, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import sys; sys.path.insert(0,'py'); from fuc import fu
d=pd.read_csv('out/budyko_panel.csv'); R=json.load(open('out/results.json')); S=json.load(open('out/sens_parity.json'))
m=d.phi>0; env=np.minimum(1,d.phi[m]); g=1-d.y[m]/env
S['retention_gap']=dict(n=int(m.sum()),median=float(np.median(g)),share_within_10pct_of_envelope=float(np.mean(d.y[m]>=0.9*env)),
  by_era={k:float(np.median(g[mm[m]])) for k,mm in [('2013-2019',d.year<=2019),('2020-2021',(d.year>=2020)&(d.year<=2021)),('2022-2025',d.year>=2022)]},n_phi_zero=int((d.phi==0).sum()))
json.dump(S,open('out/sens_parity.json','w'),indent=1); print(S['retention_gap'])
out='/workspace/rl-scout-1208/docs/methods-scout/fig/2026-12-08/'; import os; os.makedirs(out,exist_ok=True)
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
TEAL='#0f766e'; AMB='#b45309'; MUT='#6b7280'
# left: standard
f,a=plt.subplots(figsize=(6,4.4)); a.scatter(d.phi,d.y,s=14,c=MUT,alpha=.6)
xs=np.linspace(0,d.phi.max(),50); b=R['A1']['ols_phi_slope']; c=d.y.mean()-b*d.phi.mean(); a.plot(xs,c+b*xs,color=AMB,lw=2.5,label=f"OLS: slope {b:.3f}, p = {R['A1']['ols_phi_p']:.2f}")
a.set_xlabel('stressed headroom / net income'); a.set_ylabel('payout / net income'); a.set_title('Usual view: payout ratio vs stress headroom',fontsize=11); a.legend(frameon=False,loc='upper right')
f.tight_layout(); f.savefig(out+'budyko_std_ols.png',dpi=150); plt.close(f)
# right: Budyko space
f,a=plt.subplots(figsize=(6,4.4)); xs=np.logspace(-1.3,np.log10(20),300)
a.fill_between([0.05,1],0,3.05,color=TEAL,alpha=.07); a.text(0.07,2.75,'headroom-limited\n(φ < 1): '+f"{100*R['data']['share_phi_lt1']:.1f}% of firm-years",fontsize=9,color=TEAL)
a.plot(xs,np.minimum(1,xs),'k--',lw=1,label='limits: payout = headroom, payout = earnings')
a.plot(xs,fu(xs,R['A1']['omega']),color=TEAL,lw=2.5,label=f"Fu curve, ω = {R['A1']['omega']:.2f} (computed)")
for (lo,hi,col,lab) in [(2013,2019,'#64748b','2013–19'),(2020,2021,AMB,'2020–21 (restrictions)'),(2022,2025,'#1d4ed8','2022–25')]:
    s=d[(d.year>=lo)&(d.year<=hi)&(d.phi>0)]; a.scatter(s.phi,s.y,s=14,c=col,alpha=.65,label=lab)
a.set_xscale('log'); a.set_xlim(0.05,20); a.set_ylim(0,3.05); a.set_xlabel('φ = stressed headroom / net income (log)'); a.set_ylabel('payout / net income')
a.set_title('Budyko space: most banks pay well below both limits',fontsize=11); a.legend(frameon=False,fontsize=8,loc='upper right')
f.tight_layout(); f.savefig(out+'budyko_space.png',dpi=150); plt.close(f)
# omega by year
by=R['A5']['by_year']; yrs=sorted(by,key=int); f,a=plt.subplots(figsize=(6.4,3.6))
w=[by[t]['omega'] for t in yrs]; lo=[by[t]['ci90'][0] for t in yrs]; hi=[by[t]['ci90'][1] for t in yrs]
a.errorbar([int(t) for t in yrs],w,yerr=[np.array(w)-lo,np.array(hi)-w],fmt='o',color=TEAL,ecolor='#99c7c1',capsize=3)
a.axvspan(2019.5,2021.5,color=AMB,alpha=.1); a.text(2019.6,max(hi)*0.93,'payout\nrestrictions',fontsize=8,color=AMB)
a.set_ylabel('Fu ω (computed)'); a.set_title('Pooled ω by stress-test year (90% bootstrap CI)',fontsize=11); f.tight_layout(); f.savefig(out+'budyko_omega_year.png',dpi=150); plt.close(f)
