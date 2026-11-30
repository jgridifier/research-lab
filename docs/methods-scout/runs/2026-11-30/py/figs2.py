import sys; sys.path.insert(0,'py'); import numpy as np, pandas as pd, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from prep import load
import os; OUT='rl/docs/methods-scout/fig/2026-11-30'; os.makedirs(OUT,exist_ok=True)
d=load(); k=d[(d.NI>0)&(d.R>0)].copy(); a2=json.load(open('a2.json'))
S=k[['D','B','R']].values/k.NI.values[:,None]
# era split for closure result
era={}
for lab,sub in [('2013-19',k[k.year<=2019]),('2020-25',k[k.year>=2020])]:
    Ss=sub[['D','B','R']].values/sub.NI.values[:,None]; q=sub[(sub.D>0)&(sub.B>0)]; L=np.log(q[['D','B']].values)
    era[lab]=dict(n=int(len(sub)),raw_corr=float(np.corrcoef(Ss[:,0],Ss[:,1])[0,1]),n_pos=int(len(q)),rho_DB=float(1-np.var(L[:,0]-L[:,1])/(np.var(L[:,0])+np.var(L[:,1]))))
json.dump(era,open('a2_era.json','w'),indent=1); print(era)
fig,a=plt.subplots(figsize=(5.4,4.6))
a.scatter(S[:,0],S[:,1],s=14,c='#888',alpha=.7); a.set_xlabel('dividends / NI'); a.set_ylabel('buybacks / NI'); a.set_xlim(0,1); a.set_ylim(0,1)
a.set_title(f"Usual view: raw shares, r = {a2['obs_raw_share_corr']:+.2f}\n(\"no link\"; closure alone would give {a2['null_raw_mean']:+.2f})",fontsize=10)
plt.tight_layout(); plt.savefig(f'{OUT}/coda_raw.png',dpi=130); plt.close()
fig,b=plt.subplots(figsize=(5.4,4.6))
def tern(S): 
    x=S[:,1]+0.5*S[:,2]; y=np.sqrt(3)/2*S[:,2]; return x,y   # D bottom-left, B bottom-right, R top
# vertices: D=(0,0), B=(1,0), R=(.5,.866)
x=S[:,1]+0.5*S[:,2]; y=np.sqrt(3)/2*S[:,2]
b.plot([0,1,.5,0],[0,0,np.sqrt(3)/2,0],c='k',lw=1)
pos=(k.D>0)&(k.B>0)
b.scatter(x[~pos.values],y[~pos.values],s=14,c='#d89b1d',alpha=.8,label='zero part (essential; boundary)')
b.scatter(x[pos.values],y[pos.values],s=14,c='#0b7285',alpha=.7,label='all three parts > 0')
# Aitchison centre of positive subset
q=k[pos]; L=np.log(q[['D','B','R']].values/q.NI.values[:,None]); g=np.exp(L.mean(0)); g/=g.sum(); b.scatter([g[1]+.5*g[2]],[np.sqrt(3)/2*g[2]],marker='*',s=220,c='crimson',zorder=5,label='Aitchison centre')
for t,(px,py) in zip(['dividends','buybacks','retained'],[(0,-.05),(1,-.05),(.5,.9)]): b.text(px,py,t,ha='center',fontsize=9)
b.set_aspect('equal'); b.axis('off'); b.legend(fontsize=7,loc='upper right',frameon=False)
b.set_title(f"Compositional view: ternary of (D, B, retained)\nlog-ratio proportionality ρ(D,B) = {a2['obs_lr']['rho_DB']:+.2f}; null band {a2['null_lr_band']['rho_DB'][0]:+.2f} to {a2['null_lr_band']['rho_DB'][1]:+.2f}",fontsize=10)
plt.tight_layout(); plt.savefig(f'{OUT}/coda_ternary.png',dpi=130); plt.close()
# A1 coefficient plot
r=json.load(open('a1.json')); fig,ax=plt.subplots(1,2,figsize=(10,3.6))
labs={'dd_z':'CET1 drawdown','pt_z':'SA pre-tax income','ll_z':'SA loan-loss rate'}
for a,(y,tt) in zip(ax,[('b1','b1 = ln(payout / retained): how much'),('b2','b2 = ln(dividends / buybacks): which channel')]):
    for i,c in enumerate(labs):
        co=r[y]['coef'][c]; t=r[y]['t_cluster'][c]; se=co/t if t!=0 else 0
        a.errorbar(co,i,xerr=1.96*abs(se),fmt='o',c='#0b7285'); a.text(co,i+.22,f"t={t:+.2f}, perm p={r[y]['perm_p'][c]:.3f}",ha='center',fontsize=7)
    a.axvline(0,c='k',lw=.7); a.set_yticks(range(3)); a.set_yticklabels(labs.values()); a.set_title(f"{tt} (n={r[y]['n']})",fontsize=9); a.set_xlabel('coefficient per 1 within-year SD (95% firm-cluster CI)')
plt.tight_layout(); plt.savefig(f'{OUT}/coda_a1.png',dpi=130); plt.close()
