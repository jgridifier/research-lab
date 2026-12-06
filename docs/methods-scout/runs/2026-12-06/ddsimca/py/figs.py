import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.stats import chi2
S=json.load(open('out/a1_points.json'))
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
def accept(ax,key,title):
    d=S[key]; h=np.array(d['h']); q=np.array(d['q']); Nh,Nq,Nf=d['Nh'],d['Nq'],d['Nf']; I=len(h)
    pos=np.array(d['pos']); clean=np.array(d['clean']); other=~pos&~clean
    x=np.log1p(h); y=np.log1p(q)
    for lim,ls,lab in [(chi2.ppf(0.95,Nf),'-','extreme limit (α = 0.05)'),(chi2.ppf(0.99**(1/I),Nf),'--','outlier limit (γ = 0.01)')]:
        hh=np.linspace(0,lim/Nh,400); qq=(lim-Nh*hh)/Nq
        ax.plot(np.log1p(hh),np.log1p(np.clip(qq,0,None)),ls,color='#0F2A23',lw=1.4,label=lab)
    ax.scatter(x[clean],y[clean],s=9,c='#9aa5a1',alpha=.6,label='no planted mismatch',lw=0)
    ax.scatter(x[other],y[other],s=16,c='#d99a2b',alpha=.85,label='other planted mismatch / drift',lw=0)
    ax.scatter(x[pos],y[pos],s=34,c='#c0392b',marker='D',label='planted: stated people, actually vendor',edgecolor='white',lw=.5)
    ax.set_xlabel('score distance  log(1 + h/h₀)'); ax.set_ylabel('orthogonal distance  log(1 + q/q₀)'); ax.set_title(title,fontsize=10,loc='left')
fig,axs=plt.subplots(1,2,figsize=(11,4.6))
accept(axs[0],'Corning_mock_C1','Corning mock: class "people" (683 programs, A = 1)')
accept(axs[1],'MorganStanley_mock_C1','Morgan Stanley mock: class "people" (957 programs, A = 1)')
fig.legend(*axs[1].get_legend_handles_labels(),fontsize=8,loc='lower center',ncol=5,frameon=False)
fig.suptitle('DD-SIMCA acceptance plots — SYNTHETIC mock ZBB books (computed)',x=0.01,ha='left',fontsize=11)
fig.tight_layout(rect=(0,0.07,1,1)); fig.savefig('fig/ddsimca_acceptance.png',dpi=150)
# standard view: Mahalanobis chi2(6) distances, sorted
fig,ax=plt.subplots(figsize=(5.6,4.4))
d=S['MorganStanley_mock_C1']
import sys; sys.path.insert(0,'py'); from prep import load
F,lab,mis,drift,_=load('MorganStanley_mock'); X=F[lab.stated_cost_type=='people'].values
mu=X.mean(0); Si=np.linalg.pinv(np.cov(X,rowvar=False)); md=np.einsum('ij,jk,ik->i',X-mu,Si,X-mu)
pos=np.array(d['pos']); order=np.argsort(md); r=np.arange(len(md))
ax.scatter(r,np.log1p(md[order]),s=6,c=np.where(pos[order],'#c0392b','#9aa5a1'))
ax.scatter(r[pos[order]],np.log1p(md[order][pos[order]]),s=30,c='#c0392b',marker='D',edgecolor='white',lw=.5,label='planted vendor')
ax.axhline(np.log1p(chi2.ppf(0.95,6)),color='#0F2A23',lw=1.2,label='χ²(6) 95% cut')
ax.set_xlabel('programs, sorted'); ax.set_ylabel('log(1 + Mahalanobis D²)'); ax.legend(frameon=False,fontsize=8)
ax.set_title('Usual view: one distance, one cut (MS mock, "people")',fontsize=10,loc='left')
fig.tight_layout(); fig.savefig('fig/ddsimca_std_maha.png',dpi=150)
print('ok')
