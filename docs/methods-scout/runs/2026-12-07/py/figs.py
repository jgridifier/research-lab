import json, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R=json.load(open('out/gdm_results.json')); p=pd.read_csv('out/panel.csv').set_index('month')
x=pd.read_csv('out/ispline_x.csv'); y=pd.read_csv('out/ispline_y.csv')
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False})
C={'Geographic':'#0F2A23','pb':'#c0392b','rr':'#1f7a6d','fails':'#d99a2b','rate':'#7b8a86'}
L={'Geographic':'time\n(months since 2018-05)','pb':'Form PF prime-broker\nborrowing ($bn, log axis)','rr':'Form PF reverse-repo\nborrowing ($bn, log axis)','fails':'PD financing fails\n($mn, log axis)','rate':'DVP overnight\nrate (%)'}
fig,axs=plt.subplots(1,5,figsize=(13,3.4),sharey=True)
for ax,v in zip(axs,['Geographic','rr','pb','fails','rate']):
    xx=x[v].values; yy=y[v].values
    if v in ('pb','rr','fails'): xx=np.exp(xx)
    ax.plot(xx,yy,color=C[v],lw=2.2)
    if v in ('pb','rr','fails'): ax.set_xscale('log')
    ax.set_title(f"{v if v!='Geographic' else 'time'}: sum {R['A1']['csum'][v]:.3f}",fontsize=9,loc='left',color=C[v])
    ax.set_xlabel(L[v],fontsize=8)
lo,hi=np.exp(R['A1b']['pb']['lo']),np.exp(R['A1b']['pb']['hi']); axs[2].axvspan(lo,hi,color='#c0392b',alpha=.08)
axs[0].set_ylabel('partial turnover f(x)\n(link scale, η units)')
fig.suptitle(f"GDM on the repo venue×tenor mix, 2018-05..2025-12 (92 months; deviance explained {R['A1']['expl']:.1f}%) — computed",x=0.01,ha='left',fontsize=10)
fig.tight_layout(); fig.savefig('fig/gdm_isplines.png',dpi=150)
# standard view: BC vs |d log pb| (partial Mantel)
S=p.filter(like='s_').values; n=len(S); I,J=np.triu_indices(n,1)
bc=np.abs(S[I]-S[J]).sum(1)/(S[I]+S[J]).sum(1); dpb=np.abs(p.pb.values[I]-p.pb.values[J]); dt=np.abs(I-J)
fig,ax=plt.subplots(figsize=(5.6,4.2))
sc=ax.scatter(dpb,bc,c=dt,s=4,cmap='viridis',alpha=.6,lw=0); cb=fig.colorbar(sc,ax=ax); cb.set_label('months apart',fontsize=8)
A=R['A3a']; ax.set_xlabel('|Δ log prime-broker borrowing| between the two months'); ax.set_ylabel('Bray–Curtis mix dissimilarity')
ax.set_title(f"Usual view: partial Mantel r = {A['partial_mantel_r']:.2f}, site-permutation p = {A['partial_mantel_p_siteperm']:.3f}\n(\"significant\"; a time-respecting shift null gives p = {A['partial_mantel_p_shift']:.3f})",fontsize=8.5,loc='left')
fig.tight_layout(); fig.savefig('fig/gdm_std_mantel.png',dpi=150)
# walk-forward
P=pd.read_csv('out/a3b_all.csv',index_col=0)
fig,ax=plt.subplots(figsize=(8,3.2)); t=pd.PeriodIndex(P.index,freq='M').to_timestamp()
ax.plot(t,P.y,color='#0F2A23',lw=2,label='actual 12-month mix turnover (BC)')
for c,col in [('ardl','#7b8a86'),('sarimax','#d99a2b'),('gdm','#1f7a6d')]: ax.plot(t,P[c],color=col,lw=1.3,label=c.upper() if c!='gdm' else 'GDM (blank = fit failed)')
ax.legend(frameon=False,fontsize=7.5,ncol=4,loc='upper left'); ax.set_ylabel('BC(t, t−12)'); ax.set_title('Walk-forward 2022-01..2025-12 (computed)',fontsize=9,loc='left')
fig.tight_layout(); fig.savefig('fig/gdm_walkforward.png',dpi=150); print('ok')
